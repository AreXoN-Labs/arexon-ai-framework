"""Stable installed launcher for the owned Codex command and MCP endpoint."""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import stat
import sys


def private(path, limit):
    if path.resolve(strict=True) != path:
        raise ValueError('Redirected integration input')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK),'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_nlink != 1 or info.st_size > limit):
            raise ValueError('Unsafe integration input')
        raw = stream.read(limit+1)
        if len(raw) != info.st_size:
            raise ValueError('Integration input changed')
        return raw


def owned_directory(path):
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError('Integration directories must be owner-private')


def selected_delivery(home):
    owned_directory(home)
    if not (home/'codex-control/codex-integration.json').exists():
        raise ValueError('Automatic integration is disabled')
    pointer = json.loads(private(home/'active.json',65536))
    app = Path(pointer['app'])
    if (app.name != 'app' or app.parent.parent != home/'versions'
            or not re.fullmatch(r'[0-9a-f]{64}',app.parent.name)
            or app.resolve(strict=True) != app):
        raise ValueError('Invalid active integration pointer')
    owned_directory(app.parent)
    manifest = json.loads(private(app.parent/'delivery.json',131072))
    if manifest['sha256'] != 'sha256:'+app.parent.name:
        raise ValueError('Integration receipt differs from the active release')
    adapter = app.parent/'adapter'
    compatibility = app.parent/'compatibility'
    if os.path.lexists(compatibility):
        owned_directory(compatibility)
        binding = json.loads(private(compatibility/'binding.json',131072))
        if (set(binding) != {'app', 'adapter', 'source_release'} or binding['app'] != manifest['sha256']
                or 'runtime' in manifest or not re.fullmatch(r'sha256:[a-f0-9]{64}', binding['source_release'])):
            raise ValueError('Rollback adapter belongs to another application')
        source = home/'versions'/binding['source_release'][7:]
        owned_directory(source)
        source_manifest = json.loads(private(source/'delivery.json',131072))
        if (source_manifest['sha256'] != binding['source_release']
                or source_manifest['adapter'] != binding['adapter'] or 'runtime' not in source_manifest):
            raise ValueError('Rollback adapter differs from its verified delivery')
        manifest = dict(manifest, adapter=binding['adapter'])
        adapter = compatibility
    path = adapter/'tools/macos_delivery.py'
    raw = private(path,1024*1024)
    if 'sha256:'+hashlib.sha256(raw).hexdigest() != manifest['adapter']['tools/macos_delivery.py']:
        raise ValueError('Selected integration adapter changed')
    spec = importlib.util.spec_from_file_location('active_arexon_delivery',path)
    delivery = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),'exec'),delivery.__dict__)
    app, adapter, manifest = delivery.app_release(home,app)
    delivery.check_adapter(adapter,manifest['adapter'])
    if 'tools/automatic_codex.py' not in manifest['adapter']:
        raise ValueError('The selected release has no automatic integration adapter')
    return app,adapter,delivery


def enrollment_deadline(*_):
    raise TimeoutError('Optional AreXoN startup exceeded its time budget')


def prepare_launch(home, args):
    if not args or not Path(args[0]).is_absolute():
        return 2
    executable, *arguments = args
    if Path(executable) == home/'codex-bin/codex':
        return 2
    try:
        # Keep all other native subcommands and override-bearing argv out of enrollment.
        if (sys.flags.isolated and sys.flags.no_site
                and os.environ.get('AREXON_NATIVE_ONLY') != '1'
                and arguments[:1] not in (['--version'], ['-V'], ['--help'], ['-h'])):
            signal.signal(signal.SIGALRM,enrollment_deadline)
            signal.alarm(12)
            app, adapter, delivery = selected_delivery(home)
            helper = delivery.module(adapter/'tools/automatic_codex.py')
            settings = helper.settings(home)
            if settings and settings['enabled'] and settings['codex'] == executable:
                with delivery.lifecycle_lock(home, usage=True, shared=True):
                    helper.enroll_for_launch(home,app,adapter,delivery,arguments)
    except Exception:
        # The client remains available during rollback, removal, or a failed probe.
        return 2
    return 0


def main(args):
    home = Path(__file__).absolute().parent
    if args[:1] == ['prepare']:
        return prepare_launch(home,args[1:])
    try:
        if not (sys.flags.isolated and sys.flags.no_site) or sys.platform not in ('darwin','linux'):
            raise ValueError('Unsupported automatic integration runtime')
        if os.environ.get('AREXON_NATIVE_ONLY') == '1':
            raise ValueError('AreXoN was disabled for this Codex process')
        app,adapter,delivery = selected_delivery(home)
        helper = delivery.module(adapter/'tools/automatic_codex.py')
        if not helper.integration_enabled(home):
            raise ValueError('Automatic integration is disabled')
        if (args[:2] != ['--app',str(home)] or args[2:3] != ['--project-root']
                or len(args) < 5 or args[4] != 'mcp-lite'
                or args.count('--delivery-root') or args.count('--app') != 1):
            raise ValueError('Unexpected stable MCP arguments')
        with delivery.lifecycle_lock(home, usage=True, shared=True):
            return delivery.run_adapter(adapter,['--app',str(app),*args[2:],'--delivery-root',str(home)])
    except Exception as error:
        print(f'AreXoN Lite transport unavailable: {error}',file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
