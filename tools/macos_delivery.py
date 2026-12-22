#!/usr/bin/env python3
"""macOS arm64 guided intake using the existing daily-local lifecycle."""
import argparse
from contextlib import contextmanager, ExitStack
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
DEFAULT_HOME = Path.home() / ('Library/Application Support/AreXoN Lite' if sys.platform == 'darwin'
                              else '.local/share/arexon-lite')
PSF_PYTHON = Path('/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14')
PIN = re.compile(r'sha256:[a-f0-9]{64}\Z')
PROJECT_ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,62}\Z')
STARTUP = ('-I', '-S', '-B')
EXTRA_COMPONENTS = (
    'tools/macos_release.py', 'tools/macos_delivery.py', 'tools/monitor_report.py',
    'tools/monitor_dashboard.html', 'tools/session_monitor.py', 'tools/macos_codex.py', 'tools/monitor_history.py',
    'tools/automatic_codex.py', 'tools/codex_integration_entry.py', 'tools/runtime_selection.py',
)
LAUNCHER = b'''#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
exec /Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -S -B "$root/launch.py" "$@"
'''


UNINSTALLER = b'''#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
runtime=/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14
/usr/bin/codesign --verify --strict --all-architectures \
    '-R=anchor apple generic and certificate leaf[subject.OU] = "BMM5U3QVKW"' "$runtime"
helper="$root/uninstall-@SHA256@.py"
[ -f "$helper" ] && [ ! -L "$helper" ] || exit 2
observed=$(/usr/bin/shasum -a 256 "$helper")
[ "${observed%% *}" = '@SHA256@' ] || {
    printf '%s\\n' 'The AreXoN uninstall helper differs from the installed copy.' >&2
    exit 2
}
exec "$runtime" -I -S -B "$helper" --state-dir "$root" uninstall --interactive
'''
UNINSTALL_DIALOG = '''
on run argv
    display dialog (item 1 of argv) with title "Uninstall AreXoN Lite" buttons {"Cancel", "Remove with data", "Remove application"} default button "Cancel" cancel button "Cancel" with icon caution
end run
'''
PURGE_DIALOG = '''
on run argv
    display dialog (item 1 of argv) with title "Remove AreXoN Lite data" default answer "" buttons {"Cancel", "Confirm"} default button "Cancel" cancel button "Cancel" with icon caution
    return text returned of result
end run
'''
PURGE_CONFIRMATION = 'REMOVE AREXON DATA'



def module(path):
    spec = importlib.util.spec_from_file_location('_arexon_delivery_' + path.stem, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = result
    spec.loader.exec_module(result)
    return result


def digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def read(path, limit, *, private=False, dir_fd=None):
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0), dir_fd=dir_fd)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_size > limit
                or getattr(info, 'st_file_attributes', 0) & 0x400
                or private and (info.st_uid != os.getuid() or info.st_mode & 0o077)):
            raise ValueError(f'Unsafe input: {path.name}')
        body = stream.read(limit + 1)
        end = os.fstat(stream.fileno())
        if len(body) != info.st_size or info.st_mtime_ns != end.st_mtime_ns:
            raise ValueError(f'Changed input: {path.name}')
        return body


def document(path, *, private=False):
    return json.loads(read(path, 131072, private=private))


def automatic_receipt(home):
    fd = os.open(home/'codex-control',os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        if info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError('Unsafe automatic Codex settings directory')
        result = json.loads(read(Path('codex-integration.json'),131072,private=True,dir_fd=fd))
        if not isinstance(result,dict):
            raise ValueError('Invalid automatic Codex receipt')
        return result
    finally:
        os.close(fd)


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
    if shutil.disk_usage(directory).free - (13 * peak_bytes + 9) // 10 < 30 * 1024**3:
        raise ValueError('Installation peak and rollback must leave 30 GiB free')


@contextmanager
def lifecycle_lock(home, *, usage=False, shared=False, dashboard_writer=False):
    import fcntl

    name = 'dashboard-refresh.lock' if dashboard_writer else 'uninstall-usage.lock' if usage else 'lifecycle.lock'
    fd = os.open(home/name, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_nlink != 1):
            raise ValueError('Unsafe lifecycle lock')
        kind = fcntl.LOCK_SH if shared else fcntl.LOCK_EX
        try:
            fcntl.flock(stream, kind | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError('Another AreXoN operation is active for this installation. Native Codex remains available.') from error
        yield stream.fileno()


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
    fields = {'format', 'wheel', 'sha256', 'source', 'version', 'adapter'}
    if (type(manifest) is not dict or set(manifest) not in (fields, fields | {'target'})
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
    if sys.platform == 'linux':
        if (platform.machine() not in ('x86_64','aarch64') or sqlite3.sqlite_version_info < (3, 51, 3)):
            raise ValueError('Linux intake requires the target architecture and SQLite 3.51.3 or later')
        return
    if sys.platform != 'darwin' or platform.machine() not in ('arm64', 'x86_64') or sys.version_info[:3] != (3, 14, 11):
        raise ValueError('This delivery requires a supported macOS architecture and CPython 3.14.11')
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
    compatibility = release/'compatibility'
    if os.path.lexists(compatibility):
        private_directory(compatibility)
        binding = document(compatibility/'binding.json', private=True)
        if (set(binding) != {'app', 'adapter', 'source_release'} or binding['app'] != manifest['sha256']
                or 'runtime' in manifest or not PIN.fullmatch(binding['source_release'])):
            raise ValueError('Rollback adapter belongs to another application')
        source = private_directory(home/'versions'/binding['source_release'][7:])
        source_manifest = document(source/'delivery.json', private=True)
        if (source_manifest['sha256'] != binding['source_release']
                or source_manifest['adapter'] != binding['adapter'] or 'runtime' not in source_manifest):
            raise ValueError('Rollback adapter differs from its verified delivery')
        return app, compatibility, dict(manifest, adapter=binding['adapter'])
    return app, release/'adapter', manifest


def active(home):
    result = document(home/'active.json', private=True)
    if type(result) is not dict or set(result) != {'app'} or type(result['app']) is not str:
        raise ValueError('Invalid active application pointer')
    app, adapter, manifest = app_release(home, Path(result['app']))
    check_adapter(adapter, manifest['adapter'])
    return app, adapter, manifest


def install_shortcut(home, from_adapter, *, require_current=False):
    if sys.platform == 'linux':
        from shlex import quote

        entrypoint = read(from_adapter/'tools/macos_delivery.py', 1024*1024)
        sha = digest(entrypoint).removeprefix('sha256:')
        helper = home/f'uninstall-{sha}.py'
        if not os.path.lexists(helper):
            write_new(helper, entrypoint)
        if read(helper, 1024*1024, private=True) != entrypoint:
            raise ValueError('Linux uninstall helper differs from the admitted adapter')
        launcher = home/'uninstall-lite'
        script = (f'#!/bin/sh\nset -eu\n'
                  f'test ! -L {quote(str(helper))}\n'
                  f'pin=$(/usr/bin/sha256sum {quote(str(helper))})\n'
                  f'test "${{pin%% *}}" = {sha}\n'
                  f'exec {quote(sys.executable)} -I -S -B {quote(str(helper))} '
                  f'--state-dir {quote(str(home))} uninstall "$@"\n').encode()
        # A previous owned path remains usable for its exact verified helper.
        # Avoid replacing a user-edited script during install or update.
        if not os.path.lexists(launcher):
            write_new(launcher, script, 0o700)
        else:
            read(launcher, 32768, private=True)
        return
    entrypoint = read(from_adapter/'tools/macos_delivery.py', 1024*1024)
    shortcuts = (
        ('launch.py', entrypoint, 0o600),
        ('AreXoN Lite.command', LAUNCHER, 0o700),
    )
    for name, body, mode in shortcuts:
        target = home/name
        # A previous installation owns its launcher. Preserve user edits.
        if not target.exists():
            write_new(target, body, mode)
        else:
            current_body = read(target, 1024*1024, private=True)
            if name == 'launch.py' and current_body != body:
                # The visible manager keeps its stable path. Upgrade only a
                # still-verifiable earlier installation-owned front end.
                installed = private_directory(home/'versions')
                old_pin = digest(current_body)
                for release in installed.iterdir():
                    if re.fullmatch(r'[a-f0-9]{64}', release.name):
                        private_directory(release)
                        receipt = document(release/'delivery.json',private=True)
                        if (receipt.get('sha256')=='sha256:'+release.name
                                and receipt['adapter'].get('tools/macos_delivery.py')==old_pin
                                and read(release/'adapter/tools/macos_delivery.py',1024*1024,private=True)==current_body):
                            if (from_adapter/'tools/automatic_codex.py').is_file():
                                replace_owned_entry(home, target, current_body, body, from_adapter)
                            else:
                                raise ValueError('The manager requires its verified atomic publisher')
                            break
                else:
                    if require_current:
                        raise ValueError('The installed manager is not owned by a retained release')


    sha = digest(entrypoint).removeprefix('sha256:')
    helper = home/f'uninstall-{sha}.py'
    launcher = home/'Uninstall AreXoN Lite.command'
    command = UNINSTALLER.replace(b'@SHA256@', sha.encode())
    if os.path.lexists(launcher):
        current = read(launcher, 32*1024, private=True)
        for release in private_directory(home/'versions').iterdir():
            if not re.fullmatch(r'[a-f0-9]{64}', release.name):
                continue
            private_directory(release)
            manifest = document(release/'delivery.json', private=True)
            pin = manifest['adapter']['tools/macos_delivery.py']
            if not PIN.fullmatch(pin):
                raise ValueError('Unrecognized helper receipt')
            old_sha = pin.removeprefix('sha256:')
            if current == UNINSTALLER.replace(b'@SHA256@', old_sha.encode()):
                break
        else:
            raise ValueError('Found a modified uninstall shortcut. Authenticate and use the ZIP command.')
    if not os.path.lexists(helper):
        write_new(helper, entrypoint)
    if read(helper, 1024*1024, private=True) != entrypoint:
        raise ValueError('Uninstall helper differs from the admitted adapter')
    if not os.path.lexists(launcher):
        write_new(launcher, command, 0o700)
    elif current != command:
        temporary = home/('.uninstall-shortcut-'+uuid.uuid4().hex)
        try:
            write_new(temporary, command, 0o700)
            if read(launcher, 32*1024, private=True) != current:
                raise ValueError('Uninstall shortcut changed while preparing update')
            os.replace(temporary, launcher)
        finally:
            temporary.unlink(missing_ok=True)


def adapter_guard(adapter, manifest, pointer_name):
    def recheck(phase, path):
        if phase == 'BEFORE_PUBLISH' and path == pointer_name:
            check_adapter(adapter, manifest['adapter'])
    return recheck


def record_native_staging(home, manifest, bundle, source, rehearsal):
    if rehearsal or sys.platform != 'darwin':
        return
    record = module(source/'tools/macos_release.py').register_staging(bundle, manifest)
    if record is None:
        return
    destination = home/'versions'/manifest['sha256'][7:]/'native-staging.json'
    if os.path.lexists(destination):
        if document(destination, private=True) != record:
            raise ValueError('Native staging identity differs from the retained receipt')
    else:
        write_new(destination, encoded(record))


def native_staging_plans(home):
    plans = []
    for release in sorted(private_directory(home/'versions').iterdir()):
        if not re.fullmatch(r'[a-f0-9]{64}', release.name):
            continue
        private_directory(release)
        path = release/'native-staging.json'
        if not os.path.lexists(path):
            continue
        manifest = document(release/'delivery.json', private=True)
        if manifest['sha256'] != 'sha256:'+release.name:
            raise ValueError('Native staging release identity differs')
        adapter = release/'adapter'
        check_adapter(adapter, manifest['adapter'])
        wrapper = module(adapter/'tools/macos_release.py')
        record = document(path, private=True)
        plan = wrapper.prepare_staging_removal(manifest, record)
        if plan is not None:
            plans.append((wrapper, manifest, record, plan[0], path))
    return plans


def sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def install_rollback_adapter(home, app, source, candidate_manifest):
    """Retain the original PI07 app and adapter while adding a qualified bridge."""
    original = document(app.parent/'delivery.json', private=True)
    if 'runtime' in original:
        raise ValueError('The retained controller must use its original runtime')
    check_adapter(app.parent/'adapter', original['adapter'])
    target = app.parent/'compatibility'
    binding = {'app': original['sha256'], 'adapter': candidate_manifest['adapter'],
               'source_release': candidate_manifest['sha256']}
    if not os.path.lexists(target):
        with tempfile.TemporaryDirectory(prefix='.rollback-adapter-', dir=app.parent) as folder:
            stage = Path(folder)/'compatibility'
            stage.mkdir(mode=0o700)
            for name in binding['adapter']:
                output = stage/name
                output.parent.mkdir(parents=True, exist_ok=True)
                write_new(output, read(source/name, 1024*1024))
            check_adapter(stage, binding['adapter'])
            write_new(stage/'binding.json', encoded(binding))
            for root, _, _ in os.walk(stage, topdown=False):
                sync_directory(Path(root))
            stage.rename(target)
            sync_directory(app.parent)
    if document(target/'binding.json', private=True) != binding:
        raise ValueError('Conflicting rollback bridge')
    check_adapter(target, binding['adapter'])


def install_integration_entry(home, previous_app, source, candidate_manifest):
    """Replace the owned entry at its stable MCP path. Leave edited files alone."""
    name = 'codex-integration.py'
    target = home/name
    if not os.path.lexists(target):
        return
    key = 'tools/codex_integration_entry.py'
    old_manifest = document(previous_app.parent/'delivery.json', private=True)
    old = read(target, 1024*1024, private=True)
    desired = read(source/key, 1024*1024, private=True)
    if digest(desired) != candidate_manifest['adapter'][key]:
        raise ValueError('Candidate integration entry differs')
    if old == desired:
        return
    if (digest(old) != old_manifest['adapter'].get(key)
            or read(previous_app.parent/'adapter'/key, 1024*1024, private=True) != old):
        raise ValueError('The existing integration entry has owner changes')
    replace_owned_entry(home, target, old, desired, source)


def replace_owned_entry(home, target, old, desired, source):
    name = target.name
    with tempfile.TemporaryDirectory(prefix='.owned-entry-', dir=home) as folder:
        stage = Path(folder)/name
        write_new(stage, desired)
        exchange = module(source/'tools/automatic_codex.py')._exchange_shell
        exchange(target,stage)
        if read(stage, 1024*1024, private=True) != old:
            if read(target, 1024*1024, private=True) == desired:
                exchange(target,stage)
            else:
                preserved = home/('entry-conflict-'+uuid.uuid4().hex)
                stage.rename(preserved)
                sync_directory(home)
            raise ValueError('The installed entry changed before publication')
        sync_directory(Path(folder))
        sync_directory(home)


class ReleaseRuntimeOps:
    """Verified runtime workers for C09. Journal and live approval stay local."""

    def __init__(self, home, operator, controller):
        self.home = home
        self.operator = operator
        self.controller = controller
        if not (sys.platform == 'darwin' and platform.machine() == 'arm64'):
            raise ValueError('This runtime migration is qualified only for macOS arm64')
        _, adapter, manifest = app_release(home, controller)
        check_adapter(adapter, manifest['adapter'])
        module(adapter/'tools/daily.py').admit(controller)
        self.selection = module(operator/'tools/runtime_selection.py')

    def boundary(self, *, require_compatibility=False):
        names = [self.home/'runtime-anchor.json', self.operator.parent/'delivery.json',
                 self.controller.parent/'delivery.json']
        compatibility = self.controller.parent/'compatibility/binding.json'
        operator_manifest = document(names[1], private=True)
        controller_manifest = document(names[2], private=True)
        expected = encoded({'app':controller_manifest['sha256'], 'adapter':operator_manifest['adapter'],
                            'source_release':operator_manifest['sha256']})
        if require_compatibility or os.path.lexists(compatibility):
            if read(compatibility,131072,private=True) != expected:
                raise ValueError('Rollback bridge identity changed')
            check_adapter(compatibility.parent, operator_manifest['adapter'])
        self.selection.transport_command(self.home, required=True)
        return [digest(read(name, 131072, private=True)) for name in names] + [digest(expected)]

    def request(self, operation, app, profile, *args):
        if app.parent.parent != self.home/'versions' or app.name != 'app':
            raise ValueError('The application is outside this delivery')
        release = private_directory(app.parent)
        receipt = document(release/'delivery.json', private=True)
        if receipt['sha256'] != 'sha256:'+release.name:
            raise ValueError('Release receipt differs')
        adapter = release/'adapter'
        check_adapter(adapter, receipt['adapter'])
        operator_receipt = document(self.operator.parent/'delivery.json', private=True)
        check_adapter(self.operator, operator_receipt['adapter'])
        script = self.operator/'tools/runtime_selection.py'
        if operation == 'install' and 'runtime' in receipt:
            runtime = receipt['runtime']
            if not isinstance(runtime.get('fingerprint'), str) or not PIN.fullmatch(runtime['fingerprint']):
                raise ValueError('Expected a qualified runtime fingerprint')
            python = self.selection.prepared_executable(app, runtime)
            args = (*args, runtime['fingerprint'])
        elif operation == 'verify':
            python = self.selection.executable(app)
        else:
            python = sys.executable
        result = subprocess.run([python, *STARTUP, str(script), operation, str(app), profile or '', *args],
                                stdin=subprocess.DEVNULL, capture_output=True, timeout=60, check=False)
        if result.returncode or len(result.stdout) > 65536:
            raise ValueError('Release runtime validation or installation failed')
        return json.loads(result.stdout)

    def use_atomic_selector(self, manager, pointer):
        """Exchange the existing selector and the journal's staged selector."""
        import ctypes
        from arexon.workflows.operations import _read

        libc = ctypes.CDLL(None, use_errno=True)
        exchange = libc.renameatx_np
        exchange.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int,
                             ctypes.c_char_p, ctypes.c_uint]
        exchange.restype = ctypes.c_int
        legacy = manager._publish

        def swap(journal, stage, parent, name):
            if exchange(journal, os.fsencode(stage), parent, os.fsencode(name), 2):
                raise OSError(ctypes.get_errno(), 'Cannot exchange the active selector')

        def publish(change, journal, index, *, reverse=False):
            before, after = (change.after, change.before) if reverse else (change.before, change.after)
            if change.path not in (pointer, 'candidate-update.json') or before is None or after is None:
                return legacy(change, journal, index, reverse=reverse)
            stage = f'owned-before-{index}' if reverse else f'after-{index}'
            backup = f'owned-after-{index}' if reverse else f'owned-before-{index}'
            with manager._parent(change.path) as (parent, name):
                manager._notify('BEFORE_ROLLBACK' if reverse else 'BEFORE_PUBLISH', change.path)
                if (_read(parent, name, 65536) != before
                        or _read(journal, stage, 65536) != after
                        or _read(journal, backup, 65536) is not None):
                    raise ValueError('Selector or staged version changed')
                with manager._parent(change.path) as (checked, _):
                    if not os.path.samestat(os.fstat(parent), os.fstat(checked)):
                        raise ValueError('Selector directory changed')
                swap(journal, stage, parent, name)
                if _read(journal, stage, 65536) != before:
                    if _read(parent, name, 65536) == after:
                        swap(journal, stage, parent, name)
                    raise ValueError('Selector changed during exchange')
                manager._notify('AFTER_EXCHANGE', change.path)
                os.rename(stage, backup, src_dir_fd=journal, dst_dir_fd=journal)
                os.fsync(journal)
                os.fsync(parent)
                manager._notify('AFTER_SWITCH' if change.path == pointer else 'AFTER_RECEIPT_SWITCH', change.path)

        manager._publish = publish

    def verify(self, app, profile):
        return self.request('verify', app, profile)

    def install(self, wheel, app, pin, profile):
        return self.request('install', app, profile, str(wheel), pin)


def validate_paired_runtimes(home, source, spec):
    """Admit the retained control application and check the staged runtime."""
    app, adapter, manifest = active(home)
    if 'runtime' in manifest or sys.platform != 'darwin' or platform.machine() != 'arm64':
        raise ValueError('The retained controller must be a macOS arm64 release on its original runtime')
    if sys.version_info[:3] != (3, 14, 11) or sqlite3.sqlite_version_info < (3, 51, 3):
        raise ValueError('The retained controller runtime is outside the supported migration floor')
    check_adapter(adapter, manifest['adapter'])
    module(adapter/'tools/daily.py').admit(app)
    selector = module(source/'tools/runtime_selection.py')
    target = home/'versions'/('0'*64)/'app'
    process = selector.prepared_executable(target, spec)
    worker = source/'tools/runtime_selection.py'
    result = subprocess.run([process,*STARTUP,str(worker),'fingerprint'],
                            stdin=subprocess.DEVNULL,capture_output=True,timeout=60,check=False)
    if (result.returncode or len(result.stdout)>65536 or
            json.loads(result.stdout) != {'fingerprint':spec.get('fingerprint')}):
        raise ValueError('The staged runtime differs from its qualified fingerprint')


def selection_snapshot(home):
    return {'active':digest(read(home/'active.json',65536,private=True)),
            'receipt': (digest(read(home/'candidate-update.json',262144,private=True))
                        if os.path.lexists(home/'candidate-update.json') else None)}


def change(home, bundle, operation, rehearsal, runtime_package=None, *, qualified_runtime=None,
           on_event=None, expected_selection=None, operation_id=None):
    manifest, source, wheel = candidate(bundle)
    if qualified_runtime is not None:
        if operation != 'update' or sys.platform != 'darwin' or platform.machine() != 'arm64':
            raise ValueError('Runtime migration requires an existing macOS arm64 installation')
        manifest = dict(manifest, runtime=qualified_runtime)
    system = {'darwin':'macos', 'linux':'linux'}.get(sys.platform)
    if manifest.get('target', 'macos-arm64') != f'{system}-{platform.machine()}':
        raise ValueError('The verified package is for another architecture')
    if qualified_runtime is not None and not rehearsal:
        validate_paired_runtimes(home, source, qualified_runtime)
    else:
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
        if expected_selection is not None and selection_snapshot(home) != expected_selection:
            raise ValueError('The selected application or C09 receipt changed since qualification')
        if operation == 'install' and os.path.lexists(control):
            app, _, current = active(home)
            if current['sha256'] != manifest['sha256']:
                raise ValueError('An application is selected. Use update explicitly.')
            record_native_staging(home, manifest, bundle, source, rehearsal)
            install_shortcut(home, source)
            print(f'Already installed: {app}')
            return
        if operation == 'update':
            current_app, _, _ = active(home)
        release = install_adapter(home, manifest, source)
        record_native_staging(home, manifest, bundle, source, rehearsal)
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
            options = {}
            if qualified_runtime is not None:
                options['runtime_ops'] = ReleaseRuntimeOps(home, adapter, current_app)
            else:
                install_shortcut(home, adapter)
            host = updater.CandidateUpdates(control, **options)
            operation_id = operation_id or 'delivery-' + uuid.uuid4().hex
            plan = host.prepare_update(wheel, app, manifest['sha256'], 'daily-local',
                                       digest(read(control, 65536, private=True)), operation_id)
            guard = adapter_guard(adapter, manifest, control.name)
            def on_publication(phase, path):
                guard(phase, path)
                if phase == 'BEFORE_PUBLISH' and options:
                    if options['runtime_ops'].boundary() != plan.describe()['runtime_boundary']:
                        raise ValueError('Runtime boundary changed before publication')
                    if path == 'candidate-update.json':
                        install_shortcut(home, adapter, require_current=True)
                        install_integration_entry(home, current_app, adapter, manifest)
                        install_rollback_adapter(home, current_app, adapter, manifest)
                if on_event is not None:
                    on_event(phase, path)
                if phase == 'BEFORE_PUBLISH' and options:
                    guard(phase, path)
                    if options['runtime_ops'].boundary(require_compatibility=True) != plan.describe()['runtime_boundary']:
                        raise ValueError('Runtime boundary changed while preparing launchers')
            result = host.apply(plan, host.authorize(plan), on_event=on_publication)
            if result['status'] != 'UPDATED':
                raise ValueError(f'Update {result["status"]}; preserve the owned C09 journal')
        print(f'{operation.title()} complete: {manifest["version"]}')
        if sys.platform == 'darwin':
            print(f'Open {home / "AreXoN Lite.command"} for project setup.')
        else:
            print(f'Installed uninstaller: {home / "uninstall-lite"}. Select --preview or --confirm.')


def rollback(home, *, on_event=None, expected_selection=None, operation_id=None):
    storage(home)
    with lifecycle_lock(home):
        control = home/'active.json'
        if expected_selection is not None and selection_snapshot(home) != expected_selection:
            raise ValueError('The selected application or C09 receipt changed since qualification')
        receipt = document(home/'candidate-update.json', private=True)
        if receipt['kind'] != 'UPDATE':
            raise ValueError('The last operation has no retained update to roll back')
        destination, adapter, manifest = app_release(home, Path(receipt['before_app']['app']))
        check_adapter(adapter, manifest['adapter'])
        if 'tools/update_candidate.py' not in manifest['adapter']:
            raise ValueError('The previous release is missing its updater')
        _, current_adapter, current_manifest = active(home)
        options = {}
        if 'runtime' in current_manifest:
            updater = module(current_adapter/'tools/update_candidate.py')
            options['runtime_ops'] = ReleaseRuntimeOps(home, current_adapter, destination)
            options['runtime_ops'].boundary(require_compatibility=True)
            host = updater.CandidateUpdates(control, **options)
        else:
            updater = module(adapter/'tools/update_candidate.py')
            host = updater.CandidateUpdates(control)
        plan = host.prepare_rollback(digest(read(control, 65536, private=True)),
                                     operation_id or 'rollback-' + uuid.uuid4().hex, receipt['operation_id'])
        previous = plan.describe()['destination_app']
        if previous['app'] != str(destination) or previous['wheel_digest'] != manifest['sha256']:
            raise ValueError('The planned rollback destination differs from the verified release')
        guard = adapter_guard(adapter, manifest, control.name)
        def on_publication(phase, path):
            guard(phase, path)
            if on_event is not None:
                on_event(phase, path)
            if phase == 'BEFORE_PUBLISH' and options:
                guard(phase,path)
                if options['runtime_ops'].boundary(require_compatibility=True) != plan.describe()['runtime_boundary']:
                    raise ValueError('Runtime boundary changed before rollback publication')
        result = host.apply(plan, host.authorize(plan), on_event=on_publication)
        if result['status'] != 'ROLLED_BACK':
            raise ValueError('Rollback incomplete; retain the C09 journal')
        print('Rollback complete.')


def recover_runtime_update(home, operation_id, expected_receipt):
    """Explicit local recovery. Refuse state other than the two journaled snapshots."""
    storage(home, 1024**2)
    with lifecycle_lock(home):
        receipt_path = home/'candidate-update.json'
        if digest(read(receipt_path, 262144, private=True)) != expected_receipt:
            raise ValueError('Recovery receipt changed')
        receipt = document(receipt_path, private=True)
        a = Path(receipt['before_app']['app'])
        b = Path(receipt['after_app']['app'])
        _, _, ma = app_release(home, a)
        _, _, mb = app_release(home, b)
        if ('runtime' in ma) == ('runtime' in mb):
            raise ValueError('Recovery requires exactly one versioned runtime')
        controller, versioned = (b, a) if 'runtime' in ma else (a, b)
        operator = versioned.parent/'adapter'
        ops = ReleaseRuntimeOps(home, operator, controller)
        ops.boundary(require_compatibility=True)
        manifest = document(versioned.parent/'delivery.json', private=True)
        check_adapter(operator, manifest['adapter'])
        updater = module(operator/'tools/update_candidate.py')
        return updater.reconcile_runtime_transition(home/'active.json', operation_id, expected_receipt, ops)


def removal_plan(home):
    control = home/'active.json'
    selected = None
    if os.path.lexists(control):
        app, _, manifest = active(home)
        selected = (app, manifest['version'])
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
            app_release(home, app)
            lifecycle = module(release/'adapter/tools/lifecycle.py')
            receipt = document(app/'.arexon-receipt.json', private=True)
            admission = document(app/'.arexon-admission.json', private=True)
            for change in lifecycle.validate_uninstall_plan(app, receipt, admission):
                path = app/change['relative_path']
                if path.parent.resolve(strict=False) != path.parent:
                    raise ValueError('Redirected owned payload ancestor. No removal performed.')
            releases.append((app, manifest['version']))
    return selected, releases


def preview_removal(home, plan, staging=()):
    selected, releases = plan
    applications = '\n'.join(f'{version} — {app.parent.name[:12]}' for app, version in releases)
    staged = '\n'.join(path.name for _, _, _, path, _ in staging)
    return (f'Active version: {selected[1] if selected else "none"}\nInstallation: {home}\n'
            f'Application versions to remove:\n{applications or "none"}\n'
            f'Native staging to move to Trash and forget:\n{staged or "none"}\n'
            'Standard removal keeps project configuration, memory and Dashboard.\n'
            'Codex, Python and unrelated files stay in either mode.')


def require_idle_installation(home):
    # Cover already-running versions that predate the shared usage lock. Match
    # installation paths rather than unrelated or plain Codex processes.
    listing = subprocess.check_output(['/bin/ps', '-axww', '-o', 'pid=,command='],
                                      timeout=5, text=True, errors='surrogateescape')
    markers = (str(home/'versions') + '/', str(home/'launch.py'))
    for row in listing.splitlines():
        fields = row.split(maxsplit=1)
        if (len(fields) == 2 and fields[0] != str(os.getpid())
                and not (fields[1].endswith(' plain') or fields[1].endswith(' --plain'))
                and any(marker in fields[1] for marker in markers)):
            raise ValueError('Close sessions using this AreXoN installation and retry. No processes were stopped.')


def is_guided_registry(raw):
    record = json.loads(raw)
    return (type(record) is dict and set(record) == {'format', 'projects'}
            and record['format'] == 1 and type(record['projects']) is list
            and all(type(row) is dict and set(row) == {
                'id', 'mode', 'project', 'name', 'enabled', 'activated', 'pin',
            } and row['mode'] == 'session' for row in record['projects']))


def is_memory_snapshot(raw):
    record = json.loads(raw)
    if type(record) is not dict or set(record) != {'payload', 'checksum'}:
        return False
    payload = record['payload']
    if (type(payload) is not dict or payload.get('format') != 'arexon-workspace-memory-1'
            or payload.get('retention') != 'CURRENT_AND_PREVIOUS_EXPLICIT_FACTS'):
        return False
    body = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',', ':'),
                      allow_nan=False).encode()
    return digest(body) == record['checksum']


def owned_data(home):
    # This package creates only these named artifacts; never recurse into an
    # external project or trust a path contained in the registry as a target.
    files = {}

    def add(path, limit, recognise):
        if not os.path.lexists(path):
            return
        body = read(path, limit, private=True)
        if path.lstat().st_nlink != 1 or not recognise(body):
            raise ValueError(f'Cannot verify ownership of {path.relative_to(home)}. Use standard uninstall.')
        info = path.lstat()
        files[path] = (len(body), digest(body), info.st_dev, info.st_ino)

    registry = home/'projects.json'
    add(registry, 262144, is_guided_registry)
    add(home/'projects.json.lock', 0, lambda raw: raw == b'')
    add(home/'Performance Dashboard.html', 16*1024**2,
        lambda raw: raw.startswith(b'<!doctype html><!-- AreXoN Performance Dashboard -->'))
    if os.path.lexists(home/'memory'):
        for state in private_directory(home/'memory').iterdir():
            if not PROJECT_ID.fullmatch(state.name):
                raise ValueError('Unrecognized memory directory. Use standard uninstall.')
            private_directory(state)
            allowed = {'memory.json', 'memory.json.previous', '.arexon-operations'}
            if any(child.name not in allowed for child in state.iterdir()):
                raise ValueError('Unrecognized memory artifact. Use standard uninstall.')
            for name in ('memory.json', 'memory.json.previous'):
                add(state/name, 4*1024**2, is_memory_snapshot)
            journal = state/'.arexon-operations'
            if os.path.lexists(journal):
                private_directory(journal)
                if {p.name for p in journal.iterdir()} - {'owner.json', 'lock'}:
                    raise ValueError('An outstanding memory journal needs recovery. Use standard uninstall.')
                info = state.stat()
                def own_journal(raw):
                    record = json.loads(raw)
                    return (type(record) is dict and set(record) == {'format', 'owner', 'root'}
                            and record['format'] == 'arexon-owned-operations-1'
                            and record['root'] == [info.st_dev, info.st_ino])

                add(journal/'owner.json', 4096, own_journal)
                add(journal/'lock', 0, lambda raw: raw == b'')
    return files


def data_plan_pin(home, plan, files, staging=()):
    selected, releases = plan
    root = home.stat()
    scope = dict(home=str(home), device=root.st_dev, inode=root.st_ino,
                 selected=(str(selected[0].relative_to(home)), selected[1]) if selected else None,
                 applications=[(str(app.relative_to(home)), version) for app, version in releases],
                 data={str(path.relative_to(home)): record for path, record in files.items()},
                 staging={str(root):record for _, _, record, root, _ in staging})
    return digest(encoded(scope))


def purge_data(home, files):
    if owned_data(home) != files:
        raise ValueError('Data changed after preview. Run the uninstaller again.')
    flags = os.O_DIRECTORY | os.O_NOFOLLOW
    current_root = home.lstat()
    root = os.open(home, flags)
    try:
        observed_root = os.fstat(root)
        if (observed_root.st_uid != os.getuid() or observed_root.st_mode & 0o077
                or (observed_root.st_dev, observed_root.st_ino) != (current_root.st_dev, current_root.st_ino)):
            raise ValueError('Installation directory changed. Run the uninstaller again.')
        for path, expected in files.items():
            parents = path.relative_to(home).parts[:-1]
            with ExitStack() as opened:
                directory = root
                for name in parents:
                    directory = os.open(name, flags, dir_fd=directory)
                    opened.callback(os.close, directory)
                    info = os.fstat(directory)
                    if info.st_uid != os.getuid() or info.st_mode & 0o077:
                        raise ValueError('Data directory ownership changed during removal.')
                fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
                with os.fdopen(fd, 'rb') as stream:
                    info = os.fstat(stream.fileno())
                    size, pin, device, inode = expected
                    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                            or info.st_mode & 0o077 or info.st_nlink != 1
                            or (info.st_size, info.st_dev, info.st_ino) != (size, device, inode)
                            or digest(stream.read(size + 1)) != pin):
                        raise ValueError('A data file changed during removal. Reopen the preview.')
                    current = os.stat(path.name, dir_fd=directory, follow_symlinks=False)
                    if (current.st_dev, current.st_ino, current.st_mtime_ns, current.st_ctime_ns) != (
                            device, inode, info.st_mtime_ns, info.st_ctime_ns):
                        raise ValueError('A data file changed during removal. Reopen the preview.')
                    os.unlink(path.name, dir_fd=directory)
    finally:
        os.close(root)
    print(f'Removed {len(files)} identified project-data files from this Lite installation.')


def remove_manager_shortcut(home, releases):
    launcher = home/'AreXoN Lite.command'
    entry = home/'launch.py'
    if os.path.lexists(launcher) and read(launcher, 1024*1024, private=True) == LAUNCHER:
        launcher.unlink()
    if os.path.lexists(entry):
        admitted = {
            document(app.parent/'delivery.json', private=True)['adapter']['tools/macos_delivery.py']
            for app, _ in releases
        }
        if digest(read(entry, 1024*1024, private=True)) in admitted:
            entry.unlink()


def remove_registered_skills(home, releases):
    """Retire only byte-exact owned skills, even if the selected app rolled back."""
    path = home/'projects.json'
    if not os.path.lexists(path):
        return
    for app, _ in releases:
        _, adapter, manifest = app_release(home, app)
        check_adapter(adapter, manifest['adapter'])
        bridge = module(adapter/'tools/codex_project.py')
        if not hasattr(bridge, 'sync_native_skill'):
            continue
        registry = module(adapter/'tools/project_registry.py')
        try:
            module(adapter/'tools/daily.py').admit(app)
            rows = registry.Registry(path).read()
        except (OSError,ValueError,ImportError):
            print('Project skill cleanup could not read the existing registry.',file=sys.stderr)
            return
        outcomes = {}
        for row in rows:
            if row['mode'] != 'native':
                continue
            try:
                status = bridge.sync_native_skill(registry.assert_root(row),False)
            except (OSError,ValueError):
                status = 'UNAVAILABLE'
            outcomes[status] = outcomes.get(status,0) + 1
        print('Project skill cleanup: '+json.dumps(outcomes,sort_keys=True))
        return


def uninstall(home, *, expected=None, data=None, expected_staging=None):
    with lifecycle_lock(home), lifecycle_lock(home, usage=True):
        require_idle_installation(home)
        plan = removal_plan(home)
        if expected is not None and expected != plan:
            raise ValueError('The installed versions changed. Review the current preview.')
        staging = native_staging_plans(home)
        if expected_staging is not None and [entry[2:] for entry in staging] != expected_staging:
            raise ValueError('Native staging changed after preview. Run the uninstaller again.')
        if data is not None and owned_data(home) != data:
            raise ValueError('Data changed after preview. Run the uninstaller again.')
        selected, releases = plan
        if os.path.lexists(home/'codex-control/codex-integration.json'):
            enrollment = automatic_receipt(home)
            if enrollment.get('enabled') is not False or enrollment.get('shell_cleaned') is not True:
                automatic = automatic_adapter(home, releases)
                automatic[0].configure(home,sys.modules[__name__],None,enabled=False)
        control = home/'active.json'
        receipt = home/'candidate-update.json'
        if os.path.lexists(receipt):
            record = document(receipt, private=True)
            if not isinstance(record, dict) or record.get('kind') not in ('UPDATE', 'ROLLBACK'):
                raise ValueError('Unrecognized update record. Inspect the installation before removal.')
        remove_registered_skills(home,releases)
        # Stop new managed launches while owned payloads are removed.
        if selected is not None:
            control.rename(home/('removed-selection-'+uuid.uuid4().hex+'.json'))
        if os.path.lexists(receipt):
            receipt.rename(home/('retired-update-'+uuid.uuid4().hex+'.json'))
        reports = []
        for app, version in releases:
            print(f'Removing owned application {version} ({app.parent.name[:12]}).', flush=True)
            lifecycle = module(app.parent/'adapter/tools/lifecycle.py')
            reports.append((version, lifecycle.uninstall(app)))
        for version, result in reports:
            print(f'{version}: {result["state"]}. Removed {result["removed_count"]}; '
                  f'kept {result["unrelated_or_remaining_count"]}.')
        if any(result['state'] != 'REMOVED' for _, result in reports):
            raise ValueError('Uninstall retained modified or unrelated files.')
        for wrapper, manifest, record, _, path in staging:
            wrapper.remove_staging(manifest, record)
            path.unlink()
        remove_manager_shortcut(home, releases)
        if data is not None:
            purge_data(home, data)
        else:
            print('Project configuration, memory and reports were retained.')
        print('Owned application payloads removed. The dedicated uninstaller, update records and shared dependencies are kept.')


def native_dialog(script, prompt):
    outcome = subprocess.run(['/usr/bin/osascript', '-e', script, prompt],
                             check=False, capture_output=True, text=True)
    if outcome.returncode:
        if '(-128)' in outcome.stderr:
            print('Uninstall cancelled.')
            return None
        raise ValueError('The confirmation window is unavailable. Use uninstall --preview in Terminal.')
    return outcome.stdout.strip()


def uninstall_flow(home, *, interactive=False):
    plan = removal_plan(home)
    staging = native_staging_plans(home)
    preview = preview_removal(home, plan, staging)
    print(preview, flush=True)
    data = None
    if interactive:
        outcome = native_dialog(UNINSTALL_DIALOG, preview)
        if outcome is None:
            return
        if outcome == 'button returned:Remove with data':
            data = owned_data(home)
            names = '\n'.join(str(path.relative_to(home)) for path in sorted(data))
            print(f'Data deletion preview:\n{names}', flush=True)
            message = (f'{len(data)} project-data files will be erased. The complete list is in Terminal. '
                       f'Type {PURGE_CONFIRMATION} to confirm.')
            if native_dialog(PURGE_DIALOG, message) != PURGE_CONFIRMATION:
                print('Data removal cancelled. No data was removed.')
                return
        elif outcome != 'button returned:Remove application':
            raise ValueError('Unexpected uninstall confirmation result')
    uninstall(home, expected=plan, data=data, expected_staging=[entry[2:] for entry in staging])


def release_runtime(adapter):
    path = adapter/'tools/runtime_selection.py'
    if not path.is_file():
        return sys.executable
    return module(path).executable(adapter.parent/'app')


def run_adapter(adapter, args, *, env=None, entry='daily.py', inherited_fds=()):
    runtime = release_runtime(adapter)
    options = {'pass_fds': inherited_fds} if inherited_fds else {}
    return subprocess.call([runtime,*STARTUP,str(adapter/'tools'/entry),*args], env=env, **options)


def projects(home, args):
    if not args:
        args = ['list']
    if args[0] not in ('list','status','detect','add','enable','disable','launch'):
        raise ValueError('Choose a project manager command')
    if args[0]=='add' and any(a=='--mode' or a.startswith('--mode=') for a in args[1:]):
        raise ValueError('This installer uses process-scoped project configuration')
    if args[0] == 'launch' and '--plain' in args[1:]:
        app, adapter, _ = active(home)
        return subprocess.call([sys.executable,*STARTUP,str(adapter/'tools/daily.py'),
                               'projects','--registry',str(home/'projects.json'),'--app',str(app),*args],
                               env=dict(os.environ,AREXON_NATIVE_ONLY='1'))
    with lifecycle_lock(home, usage=True, shared=True):
        app, adapter, manifest = active(home)
        installed = []
        if (args[0] in ('enable','disable') and 'tools/automatic_codex.py' in manifest['adapter']
                and (home/'codex-integration.py').is_file()):
            helper = module(adapter/'tools/automatic_codex.py')
            if args[0]=='disable' or helper.integration_enabled(home):
                installed = ['--delivery-root',str(home)]
        return run_adapter(adapter,['projects','--registry',str(home/'projects.json'),'--app',str(app),*installed,*args])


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


def dashboard_profile(row, registry, bridge, version):
    """Describe configured scope without probing or starting Codex."""
    directory = registry.directory_status(row)
    configuration, memory = 'Not checked', 'Not checked'
    if directory != 'AVAILABLE':
        status = 'Unavailable' if directory == 'UNAVAILABLE' else 'UNKNOWN'
    elif row['mode'] in ('deferred','delegated'):
        status = 'Managed separately' if row['mode']=='delegated' else 'Deferred'
    elif row['activated'] and (row['mode'] == 'native' or row['enabled']):
        status = 'Registered'
        if row['mode'] == 'session':
            configuration, memory = 'Configured for launcher', 'Disabled by default'
        else:
            import tomllib

            try:
                raw = bridge.owned_server_block(Path(row['project']))
                args = tomllib.loads(raw.decode())['mcp_servers'][bridge.NAME]['args']
                if type(args) is list and all(type(value) is str for value in args):
                    configuration = 'Configured'
                    memory = 'On demand' if '--memory' in args else 'Disabled by default'
            except (OSError,ValueError,TypeError,KeyError):
                configuration = 'Owned configuration unavailable'
    else:
        status = 'Disabled'
        configuration = 'Off'
    return dict(name=row['name'],project=row['project'],availability=status,version=version,
                mcp_configuration=configuration,memory=memory)


def dashboard(home, args, *, inherited_fds=()):
    if not inherited_fds:
        private_directory(home)
        with lifecycle_lock(home,shared=True) as update, lifecycle_lock(home,dashboard_writer=True) as writer:
            return dashboard(home,args,inherited_fds=(update,writer))
    if any(a.split('=',1)[0] in ('--project-roots','--project-profiles','--session-log','--html','--refresh','--history-index','--archived-log-root','--resource-inventory') for a in args):
        raise ValueError('Dashboard input projects and output path are scoped to this installation')
    app, adapter, manifest = active(home)
    registry_tool = module(adapter/'tools/project_registry.py')
    registry = registry_tool.Registry(home/'projects.json')
    rows = registry.read()
    roots = {row['id']:row['project'] for row in rows}
    bridge=module(adapter/'tools/codex_project.py')
    profiles=[dashboard_profile(row,registry_tool,bridge,manifest['version']) for row in rows]
    storage(home)
    with tempfile.TemporaryDirectory(prefix='.dashboard-',dir=home) as scratch:
        roots_file=Path(scratch)/'roots.json'
        profiles_file=Path(scratch)/'profiles.json'
        write_new(roots_file,encoded(roots))
        write_new(profiles_file,encoded(profiles))
        inventory_args=[]
        try:
            catalog_path='arexon/library/catalog-v2.json'
            admission=read(app/'.arexon-admission.json',131072,private=True)
            pins=json.loads(admission)['payload']
            raw_catalog=read(app/catalog_path,1024*1024)
            if pins[catalog_path]!=digest(raw_catalog):
                raise ValueError('Installed catalog drift')
            catalog=json.loads(raw_catalog)['entries']
            inventory={entry['id']:entry['kind'] for entry in catalog}
            if len(inventory)!=len(catalog):
                raise ValueError('Repeated installed resource identity')
            inventory_file=Path(scratch)/'resource-inventory.json'
            write_new(inventory_file,encoded(inventory))
            inventory_args=['--resource-inventory',str(inventory_file)]
        except (OSError,ValueError,TypeError,KeyError):
            pass
        report=home/'Performance Dashboard.html'
        before=report.lstat() if report.exists() else None
        options={'inherited_fds': inherited_fds} if inherited_fds else {}
        code=run_adapter(adapter,['monitor','--project-roots',str(roots_file),'--project-profiles',str(profiles_file),
                                  '--html',str(report),*inventory_args,
                                  *(['--refresh'] if before is not None else []),*args],**options)
    if code not in (0,2):
        return code
    try:
        after=report.lstat()
    except FileNotFoundError:
        return 1
    if not stat.S_ISREG(after.st_mode) or before is not None and os.path.samestat(before,after):
        return 1
    print(report)
    return code


def native_codex(home, adapter=None):
    shim = home/'codex-bin/codex'
    search = os.pathsep.join(part for part in os.get_exec_path()
                             if Path(part).absolute() != shim.parent)
    executable = shutil.which('codex',path=search)
    if executable is not None and Path(executable).resolve() != shim:
        return executable
    try:
        native = Path(automatic_receipt(home)['codex'])
        if native.is_absolute() and native.resolve() != shim and os.access(native,os.X_OK):
            return str(native)
    except (OSError,ValueError,TypeError,KeyError):
        pass
    if sys.platform != 'darwin' or platform.machine() != 'arm64':
        return None
    if adapter is None:
        _, adapter, _ = active(home)
    vendor = adapter/'tools/macos_codex.py'
    return module(vendor).installed_client(home/'clients') if vendor.is_file() else None


def open_native_codex(home):
    executable = native_codex(home)
    if executable is None:
        raise ValueError('Codex CLI was not found. Use the verified setup to obtain it first.')
    override = 'mcp_servers.arexon_lite={enabled=false,command="/usr/bin/false"}'
    return subprocess.call([executable,'-c',override],env=dict(os.environ,AREXON_NATIVE_ONLY='1'))


def admit_enrollment_controller(home, selected_manifest):
    """Use the verified legacy payload for control-plane filesystem operations."""
    for release in private_directory(home/'versions').iterdir():
        if not re.fullmatch(r'[a-f0-9]{64}', release.name):
            continue
        compatibility = release/'compatibility/binding.json'
        if not os.path.lexists(compatibility):
            continue
        binding = document(compatibility, private=True)
        if binding.get('source_release') != selected_manifest['sha256']:
            continue
        app, adapter, manifest = app_release(home, release/'app')
        check_adapter(adapter, manifest['adapter'])
        if release_runtime(adapter) != sys.executable:
            continue
        module(adapter/'tools/daily.py').admit(app)
        return
    raise ValueError('The retained enrollment controller is unavailable')


def automatic_adapter(home, releases=()):
    for application in (None,*(row[0] for row in releases)):
        try:
            if application is None:
                app, adapter, manifest = active(home)
            else:
                app, adapter, manifest = app_release(home,application)
                check_adapter(adapter,manifest['adapter'])
            if 'tools/automatic_codex.py' not in manifest['adapter']:
                continue
            runtime = release_runtime(adapter)
            if runtime == sys.executable:
                module(adapter/'tools/daily.py').admit(app)
            else:
                module(adapter/'tools/lifecycle.py').verify_startup(app, manifest['version'], runtime=runtime)
                admit_enrollment_controller(home, manifest)
            return module(adapter/'tools/automatic_codex.py'),adapter
        except (OSError,ValueError):
            continue
    raise ValueError('No verified automatic integration adapter is available')


def configure_automatic(home, *, enabled):
    with lifecycle_lock(home):
        helper, adapter = automatic_adapter(home,() if enabled else removal_plan(home)[1])
        if enabled:
            storage(home,1024*1024)
            source = read(adapter/'tools/codex_integration_entry.py',1024*1024)
            target = home/helper.ENTRY
            if not os.path.lexists(target):
                write_new(target,source)
            if read(target,1024*1024,private=True) != source:
                raise ValueError('The installed Codex entry differs from its verified copy')
        helper.configure(home,sys.modules[__name__],native_codex(home,adapter) if enabled else None,
                         enabled=enabled)
        if not enabled:
            remove_registered_skills(home,removal_plan(home)[1])
    if enabled:
        print('Automatic AreXoN enrollment is enabled. Open a new terminal to use it. Keep native Codex trust decisions.')
    else:
        print('Automatic AreXoN enrollment is disabled. Project profiles and data were kept.')


def project_setup(home, root, *, confirmed=False):
    root = root.resolve(strict=True)
    _, adapter, _ = active(home)
    if native_codex(home,adapter) is None:
        print('Codex CLI was not found. Lite is installed. Rerun setup with --with-codex to obtain it, '
              'or enable this project later from the manager.')
        return
    if not confirmed and (not sys.stdin.isatty() or input(f'Enable optional AreXoN support for {root}? [y/N] ').strip().lower()!='y'):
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
          '5. List projects\n6. Roll back\n7. Uninstall owned applications\n'
          '8. Enable automatic Codex integration\n9. Disable automatic Codex integration')
    choice=input('Select an action, or press Return to exit: ').strip()
    if choice=='1':
        project_setup(home,Path(input('Project directory: ').strip()).expanduser())
    elif choice=='2':
        projects(home,['list'])
        return projects(home,['launch',input('Project ID: ').strip()])
    elif choice=='3':
        with lifecycle_lock(home, usage=True, shared=True):
            code=dashboard(home,[])
        report=home/'Performance Dashboard.html'
        if report.is_file():
            subprocess.run(['/usr/bin/open',str(report)],check=False)
        return code
    elif choice=='4':
        return open_native_codex(home)
    elif choice=='5':
        return projects(home,['list'])
    elif choice=='8':
        if input('Enable automatic AreXoN enrollment in Codex-trusted projects? [y/N] ').strip().lower()=='y':
            configure_automatic(home,enabled=True)
    elif choice=='9':
        configure_automatic(home,enabled=False)
    elif choice=='6' and input('Restore the prior version? [y/N] ').strip().lower()=='y':
        rollback(home)
    elif choice=='7':
        uninstall_flow(home, interactive=True)
    return 0


def main():
    parser=argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--state-dir',type=Path,default=DEFAULT_HOME)
    parser.add_argument('--runtime-package',type=Path,help='Exact vendor installer used for runtime verification')
    parser.add_argument('--rehearsal',action='store_true',help='Use retained runtime in an isolated HOME')
    sub=parser.add_subparsers(dest='operation')
    for operation in ('install','update'):
        command=sub.add_parser(operation)
        command.add_argument('--project',type=Path,help='Explicitly enable optional Codex setup for this folder')
        command.add_argument('--automatic-codex',action='store_true',
                             help='Opt in to automatic enrollment in Codex-trusted projects')
        command.add_argument('--with-codex',action='store_true',
                             help='Consent to downloading the official terminal components if Codex is missing')
    sub.add_parser('rollback').add_argument('--confirm',action='store_true',required=True)
    uninstall_command = sub.add_parser('uninstall')
    selection = uninstall_command.add_mutually_exclusive_group(required=True)
    selection.add_argument('--preview', action='store_true')
    selection.add_argument('--confirm', action='store_true')
    selection.add_argument('--interactive', action='store_true')
    selection.add_argument('--data-preview', action='store_true')
    selection.add_argument('--confirm-data-removal', choices=(PURGE_CONFIRMATION,))
    uninstall_command.add_argument('--data-plan-sha256')
    for operation in ('project','memory','dashboard'):
        sub.add_parser(operation).add_argument('arguments',nargs=argparse.REMAINDER)
    sub.add_parser('automatic-codex').add_argument('state',choices=('enable','disable','status'))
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
            if args.with_codex and (sys.platform != 'darwin' or platform.machine() != 'arm64'):
                raise ValueError('Managed Codex download is unavailable on this architecture; use native Codex')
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
                project_setup(home,args.project,confirmed=True)
            if args.automatic_codex:
                configure_automatic(home,enabled=True)
            print('AreXoN Lite setup finished.')
        else:
            private_directory(home)
            if args.operation is None:
                return menu(home)
            if args.operation=='automatic-codex':
                if args.state=='status':
                    enabled = False
                    if (home/'codex-control/codex-integration.json').exists():
                        enabled = automatic_receipt(home).get('enabled') is True
                    print('Enabled' if enabled else 'Disabled')
                else:
                    configure_automatic(home,enabled=args.state=='enable')
                return 0
            if args.operation in ('project','memory','dashboard'):
                forward = args.arguments[1:] if args.arguments[:1] == ['--'] else args.arguments
                if args.operation == 'project':
                    return projects(home, forward)
                with lifecycle_lock(home, usage=True, shared=True):
                    return {'memory':memory,'dashboard':dashboard}[args.operation](home,forward)
            if args.operation == 'rollback':
                rollback(home)
            elif args.preview or args.data_preview:
                plan = removal_plan(home)
                staging = native_staging_plans(home)
                print(preview_removal(home, plan, staging))
                if args.data_preview:
                    data = owned_data(home)
                    print('Project-data files eligible for separate removal:')
                    for path in sorted(data):
                        print(path.relative_to(home))
                    print(data_plan_pin(home, plan, data, staging))
            elif args.confirm_data_removal:
                plan, data = removal_plan(home), owned_data(home)
                staging = native_staging_plans(home)
                if args.data_plan_sha256 != data_plan_pin(home, plan, data, staging):
                    raise ValueError('A matching --data-plan-sha256 from uninstall --data-preview is required.')
                uninstall(home, expected=plan, data=data, expected_staging=[entry[2:] for entry in staging])
            else:
                uninstall_flow(home, interactive=args.interactive)
        return 0
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as error:
        print(f'AreXoN Lite: {error}',file=sys.stderr)
        return 2


if __name__=='__main__':
    sys.exit(main())
