#!/usr/bin/env python3
"""Rebuild the pinned research CPython in an externally isolated owned workspace.

No downloads, dependency installation, shell=True, cleanup or global changes.
This maintainer tool is not an OS sandbox or a product runtime admission grant.
Failed workspaces are retained; they are never automatically retried or replaced.
"""
import sys
sys.dont_write_bytecode = True

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import tarfile
import time

SOURCE_SHA256 = '700b6544c39dab58dcde2d9358e77a3408995aa1bf9fa6eb51105432fe4e6335'
SOURCE_URL = 'https://www.python.org/ftp/python/3.14.11/Python-3.14.11.tar.xz'
LOGICAL_PREFIX = '/arexon-cpython-3.14.11'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def anchored(path):
    path = path.absolute()
    for node in (path, *path.parents):
        if node.is_symlink():
            raise ValueError('Redirected path')
    if path.resolve() != path:
        raise ValueError('Noncanonical path')
    return path


def inventory(root):
    files = []
    logical = allocated = 0
    for path in sorted(root.rglob('*')):
        st = path.lstat()
        logical += st.st_size
        allocated += st.st_blocks * 512
        if path.is_symlink():
            files.append({'path': str(path.relative_to(root)), 'link': os.readlink(path)})
        elif path.is_file():
            files.append({'path': str(path.relative_to(root)), 'bytes': st.st_size,
                          'sha256': digest(path)})
    return {'logical_bytes': logical, 'allocated_bytes': allocated, 'files': files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('archive', 'work-dir', 'prefix', 'cc', 'sdk'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    if platform.system() != 'Darwin' or not (sys.flags.isolated and sys.flags.no_site):
        raise SystemExit('Requires macOS and isolated/no-site host Python')
    archive, work, prefix, cc, sdk = map(anchored,
        (args.archive, args.work_dir, args.prefix, args.cc, args.sdk))
    if digest(archive) != SOURCE_SHA256 or archive.stat().st_size != 24249692:
        raise ValueError('Unadmitted source archive')
    if work.exists() or prefix.exists() or work == prefix or work in prefix.parents or prefix in work.parents:
        raise ValueError('Fresh disjoint destinations required')
    if any(c.isspace() for c in str(work)):
        raise ValueError('CPython make staging workspace must not contain whitespace')
    if not cc.is_file() or not (sdk / 'SDKSettings.json').is_file():
        raise ValueError('Explicit existing compiler/SDK required')
    work.mkdir(mode=0o700)
    temp = work / 'temp'
    temp.mkdir(mode=0o700)
    report = {'format_version': '1.0', 'status': 'IN_PROGRESS',
              'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'source_url': SOURCE_URL, 'source_sha256': SOURCE_SHA256,
              'source_signature': 'NOT_RUN; separate evidence required',
              'prefix': str(prefix), 'work': str(work), 'cc': str(cc),
              'logical_build_prefix': LOGICAL_PREFIX,
              'relocation': 'Owned DESTDIR staging then same-volume rename; fresh admission required',
              'cc_sha256': digest(cc), 'sdk': str(sdk),
              'sdk_settings_sha256': digest(sdk / 'SDKSettings.json'),
              'disk_before': dict(zip(('total', 'used', 'free'), shutil.disk_usage(work))),
              'steps': [], 'admission': 'NOT_GRANTED_BY_BUILD'}
    output = work / 'build-manifest.json'

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n')

    # Construct from scratch; no inherited compiler, loader, configure or Python inputs.
    flags = '-isysroot ' + shlex.quote(str(sdk))
    env = {'PATH': str(cc.parent) + ':/usr/bin:/bin:/usr/sbin:/sbin',
           'TMPDIR': str(temp), 'LC_ALL': 'C', 'SOURCE_DATE_EPOCH': '1796688000',
           'CC': str(cc), 'SDKROOT': str(sdk), 'CFLAGS': flags,
           'CPPFLAGS': flags, 'LDFLAGS': flags, 'CONFIG_SITE': '/dev/null',
           'MACOSX_DEPLOYMENT_TARGET': '26.5'}
    report['environment'] = env
    save()

    def run(name, argv, cwd, timeout):
        entry = {'step': name, 'argv': list(map(str, argv)), 'status': 'IN_PROGRESS'}
        report['steps'].append(entry)
        save()
        print(name + ': starting', flush=True)
        started = time.monotonic()
        with (work / (name + '.log')).open('wb') as log:
            process = subprocess.run(entry['argv'], cwd=cwd, env=env,
                                     stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
        entry.update(returncode=process.returncode, elapsed_seconds=time.monotonic()-started,
                     status='PASS' if process.returncode == 0 else 'FAIL')
        save()
        if process.returncode:
            raise ValueError(name + ' failed; preserve log and diagnose before another attempt')
        print(name + ': completed', flush=True)

    try:
        with tarfile.open(archive) as source:
            source.extractall(work / 'source', filter='data')
        source_root = work / 'source/Python-3.14.11'
        run('compiler-version', [cc, '--version'], work, 30)
        # Upstream install recipes do not quote BINDIR. Stage under a space-free
        # logical prefix, then qualify actual getpath/loader behavior at final location.
        run('configure', [source_root / 'configure', '--prefix=' + LOGICAL_PREFIX,
                         '--without-ensurepip', '--with-pkg-config=no'], source_root, 240)
        run('make', ['/usr/bin/make', '-j1'], source_root, 1800)
        prefix.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        staging = work / 'staging'
        run('install', ['/usr/bin/make', 'install', 'DESTDIR=' + str(staging),
                        'COMPILEALL_OPTS=-j1'], source_root, 900)
        if prefix.exists() or prefix.is_symlink():
            raise ValueError('Final destination changed during build')
        os.rename(staging / LOGICAL_PREFIX.lstrip('/'), prefix)
        report['runtime_inventory'] = inventory(prefix)
        report['status'] = 'BUILT_NOT_ADMITTED'
    except Exception as error:
        report.update(status='FAIL', error_type=type(error).__name__, error=str(error))
        raise
    finally:
        report['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        report['disk_after'] = dict(zip(('total', 'used', 'free'), shutil.disk_usage(work)))
        save()
    print('Runtime built; fresh external admission and qualification still required', flush=True)


if __name__ == '__main__':
    main()
