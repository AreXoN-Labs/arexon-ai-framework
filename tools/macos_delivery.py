#!/usr/bin/env python3
"""macOS arm64 guided intake using the existing daily-local lifecycle."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile
import uuid

PACKAGE = 'python-3.14.11-macos11.pkg'
DEFAULT_HOME = Path.home() / 'Library/Application Support/AreXoN Lite'
PSF_PYTHON = Path('/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14')
PIN = re.compile(r'sha256:[a-f0-9]{64}\Z')
PROJECT_ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,62}\Z')
STARTUP = ('-I', '-S', '-B')
EXTRA_COMPONENTS = (
    'tools/macos_release.py', 'tools/macos_delivery.py', 'tools/monitor_report.py',
    'tools/monitor_dashboard.html', 'tools/session_monitor.py', 'tools/macos_codex.py',
)
LAUNCHER = b'''#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
exec /Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -S -B "$root/launch.py" "$@"
'''


def module(path):
    spec = importlib.util.spec_from_file_location('_arexon_delivery_' + path.stem, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = result
    spec.loader.exec_module(result)
    return result


def digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def read(path, limit, *, private=False):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_size > limit
                or private and (info.st_uid != os.getuid() or info.st_mode & 0o077)):
            raise ValueError(f'Unsafe input: {path.name}')
        body = stream.read(limit + 1)
        end = os.fstat(stream.fileno())
        if len(body) != info.st_size or info.st_mtime_ns != end.st_mtime_ns:
            raise ValueError(f'Changed input: {path.name}')
        return body


def document(path, *, private=False):
    return json.loads(read(path, 131072, private=private))


def write_new(path, body, mode=0o600):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def private_directory(path, *, create=False):
    if path.resolve(strict=False) != path:
        raise ValueError('Refusing to use a redirected installation directory')
    if create:
        path.mkdir(mode=0o700, exist_ok=True)
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError('Use a private installation directory owned by the current user')
    return path


def storage(directory, peak_bytes=96 * 1024**2):
    block = os.statvfs(directory)
    if block.f_bavail * block.f_frsize - (13 * peak_bytes + 9) // 10 < 30 * 1024**3:
        raise ValueError('Installation peak and rollback must leave 30 GiB free')


@contextmanager
def lifecycle_lock(home):
    fd = os.open(home/'lifecycle.lock', os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_nlink != 1):
            raise ValueError('Unsafe lifecycle lock')
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def check_adapter(adapter, expected):
    # This schema is shared by the stable launcher and every release. Only
    # intake enforces the builder's exact file list for its own revision.
    if not isinstance(expected, dict) or not 1 <= len(expected) <= 64:
        raise ValueError('Invalid adapter manifest')
    for name, pin in expected.items():
        path = adapter/name
        if (not re.fullmatch(r'[A-Za-z0-9_./-]{1,160}', name)
                or any(part in ('', '.', '..') for part in name.split('/'))
                or path.resolve(strict=False) != path
                or digest(read(path, 1024*1024)) != pin):
            raise ValueError(f'Adapter component differs: {name}')
    if 'tools/daily.py' not in expected or 'tools/lifecycle.py' not in expected:
        raise ValueError('Adapter manifest misses its entry points')


def candidate(bundle):
    manifest = document(bundle/'bundle.json')
    if (type(manifest) is not dict or set(manifest) != {'format','wheel','sha256','source','version','adapter'}
            or manifest['format'] != 1 or not isinstance(manifest['wheel'], str)
            or not re.fullmatch(r'arexon_ai_framework-[a-zA-Z0-9.\+]+-py3-none-any\.whl', manifest['wheel'])
            or not isinstance(manifest['sha256'], str) or not PIN.fullmatch(manifest['sha256'])
            or not isinstance(manifest['source'], str) or not re.fullmatch(r'[a-f0-9]{40}', manifest['source'])):
        raise ValueError('Invalid delivery manifest')
    adapter = bundle/'adapter'
    check_adapter(adapter, manifest['adapter'])
    wheel = bundle/manifest['wheel']
    lifecycle = module(adapter/'tools/lifecycle.py')
    if set(manifest['adapter']) != set(lifecycle.DAILY_ADAPTER_FILES + EXTRA_COMPONENTS):
        raise ValueError('Delivery adapter manifest is incomplete')
    data = lifecycle.read_wheel(wheel, manifest['sha256'], profile='daily-local')
    if lifecycle.wheel_version(data, 'daily-local') != manifest['version']:
        raise ValueError('Delivery manifest version differs from its wheel')
    return manifest, adapter, wheel


def validate_runtime(adapter, package, home, rehearsal):
    if sys.platform != 'darwin' or platform.machine() != 'arm64' or sys.version_info[:3] != (3, 14, 11):
        raise ValueError('This delivery requires macOS arm64 and CPython 3.14.11')
    if sqlite3.sqlite_version_info < (3, 51, 3):
        raise ValueError('The selected Python does not meet the SQLite floor')
    if rehearsal:
        if home == DEFAULT_HOME or not home.is_relative_to(Path.home()):
            raise ValueError('Choose an explicit rehearsal state directory inside the isolated home')
    else:
        if Path(sys.executable).resolve(strict=True) != PSF_PYTHON.resolve(strict=True):
            raise ValueError('Run intake with the verified PSF framework interpreter')
        release = module(adapter/'tools/macos_release.py')
        release.verify_installed_runtime(package)


def install_adapter(home, manifest, source):
    versions = private_directory(home/'versions', create=True)
    release = private_directory(versions/manifest['sha256'][7:], create=True)
    adapter = release/'adapter'
    if not adapter.exists():
        with tempfile.TemporaryDirectory(prefix='.adapter-',dir=release) as folder:
            stage = Path(folder)/'adapter'
            stage.mkdir()
            for name,pin in manifest['adapter'].items():
                body = read(source/name, 1024*1024)
                if digest(body) != pin:
                    raise ValueError(f'Changed delivery component: {name}')
                target = stage/name
                target.parent.mkdir(parents=True, exist_ok=True)
                write_new(target, body)
            check_adapter(stage, manifest['adapter'])
            # Publish once, within the owned release directory and lifecycle lock.
            stage.rename(adapter)
    check_adapter(adapter, manifest['adapter'])
    record = release/'delivery.json'
    if not record.exists():
        write_new(record, encoded(manifest))
    if document(record, private=True) != manifest:
        raise ValueError('Conflicting receipt for this release directory')
    return release


def app_release(home, app):
    if (app.name != 'app' or app.parent.parent != home/'versions'
            or not re.fullmatch(r'[a-f0-9]{64}', app.parent.name)
            or app.resolve(strict=True) != app):
        raise ValueError('Invalid active application path')
    release = private_directory(app.parent)
    manifest = document(release/'delivery.json', private=True)
    if manifest['sha256'] != 'sha256:'+release.name:
        raise ValueError('Application receipt names another release')
    receipt = document(app/'.arexon-receipt.json', private=True)
    if (receipt['artifact_digest'] != manifest['sha256']
            or receipt['application_version'] != manifest['version']):
        raise ValueError('Active application receipt differs')
    return app, release/'adapter', manifest


def active(home):
    result = document(home/'active.json', private=True)
    if type(result) is not dict or set(result) != {'app'} or type(result['app']) is not str:
        raise ValueError('Invalid active application pointer')
    app, adapter, manifest = app_release(home, Path(result['app']))
    check_adapter(adapter, manifest['adapter'])
    return app, adapter, manifest


def install_shortcut(home, from_adapter):
    shortcuts = (
        ('launch.py', read(from_adapter/'tools/macos_delivery.py', 1024*1024), 0o600),
        ('AreXoN Lite.command', LAUNCHER, 0o700),
    )
    for name, body, mode in shortcuts:
        target = home/name
        # A previous installation owns its launcher. Preserve user edits.
        if not target.exists():
            write_new(target, body, mode)
        else:
            read(target, 1024*1024, private=True)


def adapter_guard(adapter, manifest, pointer_name):
    def recheck(phase, path):
        if phase == 'BEFORE_PUBLISH' and path == pointer_name:
            check_adapter(adapter, manifest['adapter'])
    return recheck


def change(home, bundle, operation, rehearsal, runtime_package=None):
    manifest, source, wheel = candidate(bundle)
    validate_runtime(source, runtime_package or bundle/PACKAGE, home, rehearsal)
    if home.resolve(strict=False) != home:
        raise ValueError('Refusing to use a redirected installation directory')
    ancestor = next(parent for parent in home.parents if parent.is_dir())
    storage(ancestor)
    if not home.parent.exists():
        if rehearsal or home == DEFAULT_HOME:
            home.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        else:
            raise ValueError('The parent of an explicit installation directory must exist')
    private_directory(home, create=True)
    storage(home)
    with lifecycle_lock(home):
        control = home/'active.json'
        if operation == 'install' and os.path.lexists(control):
            app, _, current = active(home)
            if current['sha256'] != manifest['sha256']:
                raise ValueError('An application is selected. Use update explicitly.')
            print(f'Already installed: {app}')
            return
        if operation == 'update':
            active(home)
        release = install_adapter(home, manifest, source)
        adapter = release/'adapter'
        app = release/'app'
        lifecycle = module(adapter/'tools/lifecycle.py')
        if operation == 'install':
            preflight = lifecycle.preflight(wheel, app, manifest['sha256'], profile='daily-local')
            if preflight['sqlite']['state_version_floor'] != 'MET':
                raise ValueError('Lifecycle preflight requires supported SQLite')
            install_shortcut(home, adapter)
            receipt = lifecycle.install(wheel, app, manifest['sha256'], profile='daily-local')
            lifecycle.verify_startup(app, receipt['application_version'])
            check_adapter(adapter, manifest['adapter'])
            write_new(control, encoded({'app':str(app)}))
        else:
            updater = module(adapter/'tools/update_candidate.py')
            host = updater.CandidateUpdates(control)
            operation_id = 'delivery-' + uuid.uuid4().hex
            plan = host.prepare_update(wheel, app, manifest['sha256'], 'daily-local',
                                       digest(read(control, 65536, private=True)), operation_id)
            result = host.apply(plan, host.authorize(plan),
                                on_event=adapter_guard(adapter, manifest, control.name))
            if result['status'] != 'UPDATED':
                raise ValueError(f'Update {result["status"]}; preserve the owned C09 journal')
        print(f'{operation.title()} complete: {manifest["version"]}')
        print(f'Open {home / "AreXoN Lite.command"} for project setup.')


def rollback(home):
    storage(home)
    with lifecycle_lock(home):
        control = home/'active.json'
        receipt = document(home/'candidate-update.json', private=True)
        if receipt['kind'] != 'UPDATE':
            raise ValueError('The last operation has no retained update to roll back')
        destination, adapter, manifest = app_release(home, Path(receipt['before_app']['app']))
        check_adapter(adapter, manifest['adapter'])
        if 'tools/update_candidate.py' not in manifest['adapter']:
            raise ValueError('The previous release is missing its updater')
        updater = module(adapter/'tools/update_candidate.py')
        host = updater.CandidateUpdates(control)
        plan = host.prepare_rollback(digest(read(control, 65536, private=True)),
                                     'rollback-' + uuid.uuid4().hex, receipt['operation_id'])
        previous = plan.describe()['destination_app']
        if previous['app'] != str(destination) or previous['wheel_digest'] != manifest['sha256']:
            raise ValueError('The planned rollback destination differs from the verified release')
        result = host.apply(plan, host.authorize(plan),
                            on_event=adapter_guard(adapter, manifest, control.name))
        if result['status'] != 'ROLLED_BACK':
            raise ValueError('Rollback incomplete; retain the C09 journal')
        print('Rollback complete.')


def uninstall(home):
    with lifecycle_lock(home):
        control = home/'active.json'
        selected = active(home)[0] if os.path.lexists(control) else None
        versions = private_directory(home/'versions')
        releases = []
        for release in sorted(versions.iterdir()):
            if not re.fullmatch(r'[a-f0-9]{64}', release.name):
                continue
            private_directory(release)
            manifest = document(release/'delivery.json', private=True)
            if manifest['sha256'] != 'sha256:'+release.name:
                raise ValueError('Unrecognized release directory; no uninstall performed')
            check_adapter(release/'adapter', manifest['adapter'])
            app = release/'app'
            if os.path.lexists(app):
                releases.append((app, module(release/'adapter/tools/lifecycle.py')))
        # Stop new managed launches while owned payloads are removed.
        if selected is not None:
            control.rename(home/('removed-selection-'+uuid.uuid4().hex+'.json'))
        receipt = home/'candidate-update.json'
        if os.path.lexists(receipt):
            receipt.rename(home/('retired-update-'+uuid.uuid4().hex+'.json'))
        modified = []
        for app, lifecycle in releases:
            result = lifecycle.uninstall(app)
            if result['state'] != 'REMOVED':
                modified.append(app.name + ' in ' + app.parent.name)
        if modified:
            raise ValueError('Uninstall retained modified files in ' + ', '.join(modified))
        print('Owned application payloads removed. Project configuration, memory, reports and adapter files were retained.')


def run_adapter(adapter, args):
    return subprocess.call([sys.executable,*STARTUP,str(adapter/'tools/daily.py'),*args])


def projects(home, args):
    if not args:
        args = ['list']
    app, adapter, _ = active(home)
    if args[0] not in ('list','detect','add','enable','disable','launch'):
        raise ValueError('Choose a project manager command')
    if args[0]=='add' and any(a=='--mode' or a.startswith('--mode=') for a in args[1:]):
        raise ValueError('This installer uses process-scoped project configuration')
    return run_adapter(adapter,['projects','--registry',str(home/'projects.json'),'--app',str(app),*args])


def memory(home, args):
    app, adapter, _ = active(home)
    if not args:
        raise ValueError('Supply the registered project ID and explicit memory arguments')
    key, *rest = args
    if not PROJECT_ID.fullmatch(key) or not rest:
        raise ValueError('Use memory PROJECT_ID --source FILE search QUERY or remember FACTS.json')
    if any(a.split('=',1)[0] in ('--app','--project-root','--state-dir') for a in rest):
        raise ValueError('Project memory paths are scoped to this installation')
    registry = module(adapter/'tools/project_registry.py').Registry(home/'projects.json')
    entry = registry.get(registry.read(),key)
    memory_root = home/'memory'
    state = memory_root/key
    if not state.exists():
        storage(home, 64*1024)
        private_directory(memory_root, create=True)
        private_directory(state, create=True)
    else:
        private_directory(state)
    return run_adapter(adapter,['project-memory','--app',str(app),'--project-root',entry['project'],
                                '--state-dir',str(state),*rest])


def dashboard(home, args):
    if any(a.split('=',1)[0] in ('--project-roots','--session-log','--html','--refresh') for a in args):
        raise ValueError('Dashboard input projects and output path are scoped to this installation')
    _, adapter, _ = active(home)
    registry = module(adapter/'tools/project_registry.py').Registry(home/'projects.json')
    roots = {row['id']:row['project'] for row in registry.read()}
    storage(home)
    with tempfile.TemporaryDirectory(prefix='.dashboard-',dir=home) as scratch:
        roots_file=Path(scratch)/'roots.json'
        write_new(roots_file,encoded(roots))
        report=home/'Performance Dashboard.html'
        code=run_adapter(adapter,['monitor','--project-roots',str(roots_file),'--html',str(report),
                                  *(['--refresh'] if report.exists() else []),*args])
    if report.is_file():
        print(report)
    return code


def native_codex(home, adapter=None):
    executable = shutil.which('codex')
    if executable is not None:
        return executable
    if adapter is None:
        _, adapter, _ = active(home)
    vendor = adapter/'tools/macos_codex.py'
    return module(vendor).installed_client(home/'clients') if vendor.is_file() else None


def open_native_codex(home):
    executable = native_codex(home)
    if executable is None:
        raise ValueError('Codex CLI was not found. Use the verified setup to obtain it first.')
    return subprocess.call([executable])


def project_setup(home, root):
    root = root.resolve(strict=True)
    _, adapter, _ = active(home)
    if native_codex(home,adapter) is None:
        print('Codex CLI was not found. Lite is installed. Rerun setup with --with-codex to obtain it, '
              'or enable this project later from the manager.')
        return
    if not sys.stdin.isatty() or input(f'Enable optional AreXoN support for {root}? [y/N] ').strip().lower()!='y':
        return
    key = 'project-' + hashlib.sha256(os.fsencode(root)).hexdigest()[:16]
    registry = module(adapter/'tools/project_registry.py').Registry(home/'projects.json')
    row = next((entry for entry in registry.read() if entry['project']==str(root)),None)
    if row is None:
        if projects(home,['add',key,root.name,str(root)]):
            raise ValueError('Project registration was unsuccessful')
    else:
        key = row['id']
    if projects(home,['enable',key,'--confirm']):
        raise ValueError('The project was not enabled. The native Codex entry point remains available.')
    print(f'Use project launch {key} to start Codex with the selected project profile.')


def menu(home):
    print('AreXoN Lite\n1. Enable a Codex project\n2. Open Codex for a registered project\n'
          '3. Create or refresh Performance Dashboard\n4. Open native Codex\n'
          '5. List projects\n6. Roll back\n7. Uninstall owned applications')
    choice=input('Select an action, or press Return to exit: ').strip()
    if choice=='1':
        project_setup(home,Path(input('Project directory: ').strip()).expanduser())
    elif choice=='2':
        projects(home,['list'])
        return projects(home,['launch',input('Project ID: ').strip()])
    elif choice=='3':
        code=dashboard(home,[])
        report=home/'Performance Dashboard.html'
        if report.is_file():
            subprocess.run(['/usr/bin/open',str(report)],check=False)
        return code
    elif choice=='4':
        return open_native_codex(home)
    elif choice=='5':
        return projects(home,['list'])
    elif choice=='6' and input('Restore the prior version? [y/N] ').strip().lower()=='y':
        rollback(home)
    elif choice=='7' and input('Remove owned applications and keep user data? [y/N] ').strip().lower()=='y':
        uninstall(home)
    return 0


def main():
    parser=argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--state-dir',type=Path,default=DEFAULT_HOME)
    parser.add_argument('--runtime-package',type=Path,help='Exact vendor installer used for runtime verification')
    parser.add_argument('--rehearsal',action='store_true',help='Use retained runtime in an isolated HOME')
    sub=parser.add_subparsers(dest='operation')
    for operation in ('install','update'):
        command=sub.add_parser(operation)
        command.add_argument('--project',type=Path,help='Offer optional Codex setup')
        command.add_argument('--with-codex',action='store_true',
                             help='Consent to downloading the official terminal components if Codex is missing')
    for operation in ('rollback','uninstall'):
        command=sub.add_parser(operation)
        command.add_argument('--confirm',action='store_true',required=True)
    for operation in ('project','memory','dashboard'):
        sub.add_parser(operation).add_argument('arguments',nargs=argparse.REMAINDER)
    sub.add_parser('plain')
    args=parser.parse_args()
    home=args.state_dir.expanduser().absolute()
    os.umask(0o077)
    try:
        if args.operation=='plain':
            return open_native_codex(home)
        if not (sys.flags.isolated and sys.flags.no_site):
            raise ValueError('Use Python in isolated, no-site mode')
        if args.operation in ('install','update'):
            change(home,Path(__file__).resolve().parents[2],args.operation,args.rehearsal,args.runtime_package)
            if args.with_codex:
                if shutil.which('codex') is not None:
                    print('The available Codex CLI will be reused.')
                else:
                    _, adapter, _ = active(home)
                    client = module(adapter/'tools/macos_codex.py')
                    with lifecycle_lock(home):
                        client_directory = home/'clients'
                        if client.installed_client(client_directory) is None:
                            storage(home,1024**3)
                            private_directory(client_directory,create=True)
                            client.acquire(client_directory)
                    print('Codex terminal components are ready. Sign in through Codex before the first task.')
            if args.project is not None:
                project_setup(home,args.project)
            print('AreXoN Lite setup finished.')
        else:
            private_directory(home)
            if args.operation is None:
                return menu(home)
            if args.operation in ('project','memory','dashboard'):
                forward = args.arguments[1:] if args.arguments[:1] == ['--'] else args.arguments
                return {'project':projects,'memory':memory,'dashboard':dashboard}[args.operation](home,forward)
            {'rollback':rollback,'uninstall':uninstall}[args.operation](home)
        return 0
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as error:
        print(f'AreXoN Lite: {error}',file=sys.stderr)
        return 2


if __name__=='__main__':
    sys.exit(main())
