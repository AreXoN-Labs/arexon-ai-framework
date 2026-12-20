#!/usr/bin/env python3
"""Verify official CPython intake and an independently signed AreXoN wheel manifest."""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import stat
import subprocess
import sys


RUNTIME_URL = 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-macos11.pkg'
RUNTIME_SHA256 = 'ce89b7aaf6567e80fb08ff2e99626c5779ebf40cba81bcae477060a4b7eefbf9'
PSF_INSTALLER = 'Developer ID Installer: Python Software Foundation (BMM5U3QVKW)'
NAMESPACE = 'arexon-macos-alpha'
PSF_FRAMEWORK_ID = 'org.python.Python.PythonFramework-3.14'
PSF_FRAMEWORK = Path('/Library/Frameworks/Python.framework/Versions/3.14')
PSF_REQUIREMENT = 'anchor apple generic and certificate leaf[subject.OU] = "BMM5U3QVKW"'
PSF_OPTIONAL_IDS = tuple('org.python.Python.'+name+'-3.14' for name in (
    'PythonApplications','PythonUnixTools','PythonDocumentation','PythonProfileChanges','PythonInstallPip','PythonTFramework'))


def _regular(path: Path, limit: int):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        raise ValueError('Expected an ordinary bounded input file')
    return info


def _bounded(path, limit, *, digest=False):
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor,'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size>limit:
            raise ValueError('Expected an ordinary bounded input file')
        if not digest:
            raw = stream.read(limit+1)
            if len(raw)>limit or len(raw)!=info.st_size:
                raise ValueError('Input size changed')
            return info, raw
        sha = hashlib.sha256()
        remaining = info.st_size
        while remaining:
            data = stream.read(min(remaining,1048576))
            if not data:
                raise ValueError('Input file was truncated')
            sha.update(data)
            remaining -= len(data)
        if stream.read(1):
            raise ValueError('Input file grew')
        return info, sha.hexdigest()


def _run(*args, raw=None):
    command = subprocess.run(args, input=raw, capture_output=True, timeout=60, check=False,
                             env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin','LC_ALL':'C'})
    if command.returncode != 0:
        raise ValueError(f'{Path(args[0]).name} rejected the supplied artifact')
    return (command.stdout+command.stderr).decode('utf-8',errors='replace')


def verify_runtime(package):
    if sys.platform != 'darwin' or platform.machine() != 'arm64':
        raise ValueError('This intake procedure qualifies only macOS arm64')
    package = package.absolute()
    if package.name != RUNTIME_URL.rsplit('/',1)[1]:
        raise ValueError('Expected the pinned official Python installer filename')
    before, found = _bounded(package,100_000_000,digest=True)
    if found != RUNTIME_SHA256:
        raise ValueError('Official Python installer digest mismatch')
    identity = _run('/usr/sbin/pkgutil','--check-signature',str(package))
    if not re.search(r'^\s*1\. '+re.escape(PSF_INSTALLER)+r'\s*$',identity,re.M):
        raise ValueError('Expected a verified Python Software Foundation installer certificate')
    verdict = _run('/usr/sbin/spctl','--assess','--type','install','--verbose=2',str(package))
    after = _regular(package, 100_000_000)
    if ('source=Notarized Developer ID' not in verdict or
            (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns) !=
            (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns)):
        raise ValueError('Installer notarization or stable file identity could not be established')
    return dict(status='VERIFIED_INSTALLER', source=RUNTIME_URL, sha256=RUNTIME_SHA256,
                issuer=PSF_INSTALLER, notarized=True, installed=False)


def _write_new(path, data):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def runtime_choices(package, output):
    """Emit the Apple installer choices for an operator's later approval."""
    verified = verify_runtime(package)
    desired = dict.fromkeys(PSF_OPTIONAL_IDS,0)
    desired[PSF_FRAMEWORK_ID] = 1
    raw = plistlib.dumps([
        dict(choiceIdentifier=key,choiceAttribute='selected',attributeSetting=value)
        for key,value in desired.items()
    ])
    _write_new(output,raw)
    return dict(verified,status='FRAMEWORK_ONLY_CHOICES',choices_written=True,
                system_install_performed=False,profiles_configured=False)


def verify_installed_runtime(package):
    verified = verify_runtime(package)
    executable = PSF_FRAMEWORK/'bin/python3.14'
    library = PSF_FRAMEWORK/'Python'
    if not executable.is_file() or not library.is_file():
        raise ValueError('The official Python framework is absent from its installed location')
    receipt = plistlib.loads(_run('/usr/sbin/pkgutil','--pkg-info-plist',PSF_FRAMEWORK_ID).encode())
    expected_location = '/Library/Frameworks/Python.framework'
    if (receipt.get('pkgid')!=PSF_FRAMEWORK_ID or receipt.get('volume')!='/'
        or '/'+receipt.get('install-location','').lstrip('/')!=expected_location):
        raise ValueError('The system receipt does not identify the expected Python framework location')
    _run('/usr/bin/codesign','--verify','--deep','--strict','--all-architectures',
         '-R='+PSF_REQUIREMENT,str(PSF_FRAMEWORK))
    for artifact in (executable,library):
        _regular(artifact,32_000_000)
        _run('/usr/bin/codesign','--verify','--strict','-R='+PSF_REQUIREMENT,str(artifact))
    probe = (
        'import json,platform,sqlite3,sys; '
        'db=sqlite3.connect(":memory:"); cursor=db.execute("select 42"); '
        'print(json.dumps(dict(version=list(sys.version_info[:3]),architecture=platform.machine(),'
        'prefix=sys.base_prefix,sqlite=sqlite3.sqlite_version,result=cursor.fetchone()[0])))'
    )
    observed=json.loads(_run(str(executable),'-I','-S','-B','-c',probe))
    if (observed['version'] != [3,14,11] or observed['architecture']!='arm64'
        or Path(observed['prefix']).resolve()!=PSF_FRAMEWORK.resolve() or observed['result']!=42):
        raise ValueError('Installed Python version, prefix, architecture or SQLite probe differs')
    return dict(verified,status='VERIFIED_INSTALLED_RUNTIME',installed=True,sqlite=observed['sqlite'],
                product_qualified=False)


def _lifecycle():
    spec = importlib.util.spec_from_file_location('release_lifecycle',Path(__file__).with_name('lifecycle.py'))
    lifecycle = importlib.util.module_from_spec(spec); spec.loader.exec_module(lifecycle)
    return lifecycle


def _release_wheel(lifecycle, wheel, digest):
    data = lifecycle.read_wheel(wheel, digest, profile='daily-local', allow_previous=True)
    version = lifecycle.wheel_version(data, 'daily-local', allow_previous=True)
    alpha_pattern = r'[0-9]+\.[0-9]+\.[0-9]+a[0-9]+'
    if re.fullmatch(alpha_pattern, version) is None:
        raise ValueError('A development artifact is ineligible for a release signing request')
    release_candidate = (lifecycle.DAILY_VERSION if re.fullmatch(alpha_pattern, lifecycle.DAILY_VERSION)
                         else '0.1.0a9')
    if version != release_candidate:
        raise ValueError('Wheel version is not the selected release candidate')
    return version


def verify_wheel(wheel, manifest, signature, allowed_signers, signer):
    lifecycle = _lifecycle()
    for path in (manifest, signature, allowed_signers):
        _regular(path, 65536)
    if not re.fullmatch(r'[A-Za-z0-9._@-]{1,128}',signer) or signer.startswith('-'):
        raise ValueError('Expected an explicit trusted signer principal')
    _, raw = _bounded(manifest,65536)
    _run('/usr/bin/ssh-keygen','-Y','verify','-f',str(allowed_signers.absolute()),'-I',signer,
         '-n',NAMESPACE,'-s',str(signature.absolute()),raw=raw)
    document = lifecycle.load_bootstrap().strict_json(raw)
    if (type(document) is not dict or set(document) != {'schema','revision','target','wheel','sha256','profile'}
            or document['schema'] != 'arexon-release-1' or document['target'] != 'macos-arm64'
            or document['profile'] != 'daily-local' or document['wheel'] != wheel.name
            or type(document['revision']) is not str or not re.fullmatch(r'[a-f0-9]{40}',document['revision'])
            or type(document['sha256']) is not str or not re.fullmatch(r'sha256:[a-f0-9]{64}',document['sha256'])):
        raise ValueError('Signed manifest does not describe this macOS release recipe')
    _regular(wheel, 8_388_608)
    _release_wheel(lifecycle, wheel, document['sha256'])
    return dict(status='VERIFIED_WHEEL', signer=signer, revision=document['revision'],
                sha256=document['sha256'], profile=document['profile'], installed=False)


def prepare_signing_request(wheel, revision, destination):
    """Validate the actual release-profile wheel before writing unsigned bytes."""
    if not re.fullmatch(r'[a-f0-9]{40}',revision) or revision == '0'*40:
        raise ValueError('Supply the independently accepted immutable source revision')
    _, digest = _bounded(wheel,8_388_608,digest=True)
    stamped = 'sha256:'+digest
    _release_wheel(_lifecycle(), wheel, stamped)
    document = dict(schema='arexon-release-1',revision=revision,target='macos-arm64',
                    wheel=wheel.name,sha256=stamped,profile='daily-local')
    data = (json.dumps(document,sort_keys=True,indent=2)+'\n').encode()
    _write_new(destination,data)
    return dict(status='UNSIGNED_REQUEST',sha256=stamped,revision=revision,
                signing_identity='OWNER_DECISION_REQUIRED',provenance='CALLER_SUPPLIED_REVISION_NOT_VERIFIED',
                namespace=NAMESPACE,installed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation',required=True)
    runtime = sub.add_parser('runtime'); runtime.add_argument('package',type=Path)
    installed = sub.add_parser('runtime-installed'); installed.add_argument('package',type=Path)
    choices = sub.add_parser('runtime-choices');choices.add_argument('package',type=Path)
    choices.add_argument('--output',type=Path,required=True)
    wheel = sub.add_parser('wheel'); wheel.add_argument('wheel',type=Path)
    for field in ('manifest','signature','allowed-signers'):
        wheel.add_argument('--'+field,type=Path,required=True)
    wheel.add_argument('--signer',required=True)
    request = sub.add_parser('signing-request');request.add_argument('wheel',type=Path)
    request.add_argument('--revision',required=True);request.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    try:
        if args.operation=='runtime':
            result=verify_runtime(args.package)
        elif args.operation=='runtime-installed':
            result=verify_installed_runtime(args.package)
        elif args.operation=='runtime-choices':
            result=runtime_choices(args.package,args.output)
        elif args.operation=='signing-request':
            result=prepare_signing_request(args.wheel,args.revision,args.output)
        else:
            result=verify_wheel(args.wheel,args.manifest,args.signature,args.allowed_signers,args.signer)
    except (OSError,ValueError,TypeError,KeyError,subprocess.TimeoutExpired) as error:
        parser.error(str(error))
    print(json.dumps(result,sort_keys=True))


if __name__ == '__main__':
    main()
