#!/usr/bin/env python3
"""Build only original allowlisted source using an exact admitted setuptools wheel.

No network, resolver, pip, setup.py or host package installation. Run in an already
qualified isolated build environment; this tool does not itself provide OS isolation.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import shutil
import subprocess
import zipfile

BACKEND_DIGEST = 'ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2'
REPO = Path(__file__).resolve().parents[1]


def clean_environment(temp):
    import os
    result={k:os.environ[k] for k in ('SYSTEMROOT','WINDIR','COMSPEC','PATH') if k in os.environ}
    result.update(HOME=str(temp),USERPROFILE=str(temp),TMPDIR=str(temp),TMP=str(temp),TEMP=str(temp),
                  SOURCE_DATE_EPOCH='1767225600',SETUPTOOLS_USE_DISTUTILS='local')
    return result


def source_provenance(repository, staged_source, names):
    """Match the copied bytes to one Git tree, even if a concurrent edit occurs."""
    fingerprint = hashlib.sha256()
    blobs = {}
    for name in sorted(names):
        raw = (staged_source / name).read_bytes()
        fingerprint.update(name.encode() + b'\0' + hashlib.sha256(raw).digest())
        blobs[name] = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw, usedforsecurity=False).hexdigest()
    revision = None
    try:
        candidate = subprocess.run(
            ['git', '--no-replace-objects', '-C', str(repository), 'rev-parse', '--verify', 'HEAD'],
            check=True, capture_output=True, timeout=15, text=True).stdout.strip()
        if re.fullmatch(r'[0-9a-f]{40}', candidate):
            listing = subprocess.run(
                ['git', '--no-replace-objects', '-C', str(repository), 'ls-tree', '-r', '-z', candidate],
                check=True, capture_output=True, timeout=15).stdout
            entries = {}
            for row in listing.split(b'\0'):
                if not row:
                    continue
                metadata, path = row.split(b'\t', 1)
                mode, kind, object_id = metadata.decode('ascii').split()
                name = path.decode('utf-8', errors='surrogateescape')
                if name in blobs and mode in ('100644', '100755') and kind == 'blob':
                    entries[name] = object_id
            if entries == blobs:
                revision = candidate
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return dict(source_revision=revision, source_fingerprint='sha256:' + fingerprint.hexdigest())


def build(backend_wheel, work, *, profile='bp04'):
    spec=importlib.util.spec_from_file_location('owned_lifecycle',REPO/'tools/lifecycle.py')
    lifecycle=importlib.util.module_from_spec(spec);spec.loader.exec_module(lifecycle)
    files=lifecycle.payload_files(profile)
    if hashlib.sha256(backend_wheel.read_bytes()).hexdigest()!=BACKEND_DIGEST:
        raise ValueError('Unadmitted backend artifact')
    work=work.resolve()
    work.mkdir(mode=0o700)  # Absent destination required.
    backend=work/'backend';source=work/'source';output=work/'wheel';temp=work/'temp'
    for path in (backend,source,output,temp):path.mkdir()
    with zipfile.ZipFile(backend_wheel) as archive:
        # Artifact exactly matches independent intake; no arbitrary wheel accepted here.
        for item in archive.infolist():
            target=Path(item.filename)
            if target.is_absolute() or '..' in target.parts or '\\' in item.filename:
                raise ValueError('Backend traversal')
        archive.extractall(backend)
    for relative in sorted(files):
        target=source/'src'/relative;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(REPO/'src'/relative,target)
    root_files = ('pyproject.toml', 'README.md', 'LICENSE')
    for name in root_files:
        shutil.copyfile(REPO / name, source / name)
    names = (*root_files, *(f'src/{name}' for name in files))
    provenance = source_provenance(REPO, source, names)
    version = lifecycle.payload_version(profile)
    if profile == 'daily-local' and '.dev' in version:
        revision = provenance['source_revision']
        suffix = 'g' + revision[:12] if revision else 'd' + provenance['source_fingerprint'][7:23]
        version += '+' + suffix
    for path, anchor in ((source / 'pyproject.toml', 'version = "'),
                         (source / 'src/arexon/__init__.py', "__version__ = '")):
        text = path.read_text()
        previous = anchor + lifecycle.DAILY_VERSION
        if text.count(previous) != 1:
            raise ValueError('Build version source drift')
        path.write_text(text.replace(previous, anchor + version, 1), newline='\n')
    runner=work/'build_backend.py'
    runner.write_text('import sys,os\nsys.dont_write_bytecode=True\nsys.path.insert(0,sys.argv[1])\nos.chdir(sys.argv[2])\nfrom setuptools.build_meta import build_wheel\nprint(build_wheel(sys.argv[3],config_settings={"--global-option":["--no-user-cfg"]}))\n')
    result=subprocess.run([sys.executable,'-I','-S',str(runner),str(backend),str(source),str(output)],
                          env=clean_environment(temp),capture_output=True,timeout=120)
    (work/'backend.log').write_bytes(result.stdout+result.stderr)
    if result.returncode:raise ValueError('Build failed; inspect owned local build log')
    wheels=list(output.glob('*.whl'))
    if len(wheels)!=1:raise ValueError('Expected exactly one wheel')
    wheel=wheels[0];digest='sha256:'+hashlib.sha256(wheel.read_bytes()).hexdigest()
    lifecycle.read_wheel(wheel,digest,profile=profile)
    return {'wheel':str(wheel),'sha256':digest,'bytes':wheel.stat().st_size,
            'runtime_dependencies':0,'payload_profile':profile,'version':version, **provenance}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--backend-wheel',type=Path,required=True);parser.add_argument('--work-dir',type=Path,required=True)
    parser.add_argument('--payload-profile',choices=('bp04','bp05','mvp-next','intensive-02','intensive-03','intensive-core','native-library','intelligent-rules','local-assurance','automation-local','alpha-local','daily-local'),default='bp04')
    args=parser.parse_args()
    print(json.dumps(build(args.backend_wheel,args.work_dir,profile=args.payload_profile),sort_keys=True))


if __name__=='__main__':main()
