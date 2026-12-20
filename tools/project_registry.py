"""Owner-local project catalog for the existing Lite Codex registration."""

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib

LIMIT = 256 * 1024
MODES = ('session', 'native', 'delegated', 'deferred')


def require_space(directory, peak):
    disk = os.statvfs(directory)
    if disk.f_bavail*disk.f_frsize - (13*peak+9)//10 < 30*2**30:
        raise ValueError('The destination would fall below 30 GiB free')


def canonical(path):
    resolved = Path(path).expanduser().resolve(strict=True)
    if not resolved.is_dir() or resolved in (Path(resolved.anchor), Path.home().resolve()):
        raise ValueError('Choose a project directory below a filesystem root or the home directory')
    return resolved


class Registry:
    def __init__(self, path):
        self.path = Path(path).absolute()

    def _parent(self):
        parent = self.path.parent
        info = parent.lstat()
        if parent.resolve() != parent or not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError('Registry requires a private owner directory')

    def read(self):
        self._parent()
        try:
            fd = os.open(self.path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            return []
        with os.fdopen(fd, 'rb') as f:
            info = os.fstat(f.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise ValueError('Registry requires a private owner file')
            raw = f.read(LIMIT+1)
        if len(raw) > LIMIT:
            raise ValueError('Registry size limit')
        document = json.loads(raw)
        if not isinstance(document, dict) or set(document) != {'format','projects'} or document['format'] != 1:
            raise ValueError('Unsupported project registry')
        rows = document['projects']
        self.validate(rows)
        return rows

    @staticmethod
    def validate(rows):
        if not isinstance(rows, list) or len(rows) > 256:
            raise ValueError('Unsupported project count')
        identities, paths = set(), set()
        for row in rows:
            if not isinstance(row, dict) or set(row) != {'id','name','project','mode','enabled','pin','activated'}:
                raise ValueError('Invalid registry entry')
            key, name, project, mode, enabled, pin, activated = (row[k] for k in ('id','name','project','mode','enabled','pin','activated'))
            if (not isinstance(key, str) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,62}',key)
                or not isinstance(name, str) or not 1 <= len(name.strip()) <= 120 or len(name)>120 or not name.isprintable()
                or not isinstance(project, str) or not Path(project).is_absolute() or not project.isprintable()
                or '..' in Path(project).parts or str(Path(project)) != project or len(project)>4096
                or mode not in MODES or type(enabled) is not bool or enabled and mode != 'session'
                or (enabled and (not isinstance(pin,str) or not re.fullmatch(r'[a-f0-9]{64}',pin)))
                or (not enabled and pin is not None) or type(activated) is not bool or enabled and not activated
                or key in identities or project in paths):
                raise ValueError('Invalid or duplicate project identity')
            identities.add(key)
            paths.add(project)

    @contextmanager
    def edit(self, *, write=True):
        self._parent()
        lock = self.path.with_name(self.path.name+'.lock')
        fd = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        with os.fdopen(fd, 'rb') as f:
            info = os.fstat(f.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise ValueError('Registry lock is not a private owner file')
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            rows = self.read()
            original = json.dumps(rows)
            yield rows
            if not write or original == json.dumps(rows):
                return
            self.validate(rows)
            raw = (json.dumps({'format':1,'projects':rows},ensure_ascii=False,indent=2)+'\n').encode()
            if len(raw)>LIMIT:
                raise ValueError('Registry size limit')
            require_space(self.path.parent,len(raw)+4096)
            staged = None
            try:
                with tempfile.NamedTemporaryFile(dir=self.path.parent,prefix='.projects-',delete=False) as out:
                    staged = Path(out.name)
                    out.write(raw)
                    out.flush()
                    os.fsync(out.fileno())
                os.replace(staged,self.path)
            finally:
                if staged is not None:
                    staged.unlink(missing_ok=True)

    def add(self, key, name, path, mode='session'):
        root = str(canonical(path))
        row = dict(id=key,name=name,project=root,mode=mode,enabled=False,pin=None,activated=False)
        with self.edit() as rows:
            if row not in rows:
                rows.append(row)
        return row

    @staticmethod
    def get(rows, key):
        for row in rows:
            if row['id'] == key:
                return row
        raise ValueError('Unknown project ID')

    def detect(self, path):
        here = canonical(path)
        matches = [row for row in self.read() if here.is_relative_to(Path(row['project']))]
        return max(matches, key=lambda row: len(Path(row['project']).parts), default=None)


def assert_root(entry):
    root = Path(entry['project'])
    if canonical(root) != root:
        raise ValueError('Registered directory moved or became a symlink')
    return root


def _session_settings(bridge, root, app, daily, binding=None):
    raw = bridge._server_block(root, app, daily, False)
    settings = tomllib.loads(raw.decode())['mcp_servers'][bridge.NAME]
    if binding is not None:
        registry, key = binding
        settings['args'] += ['--registry-control',str(registry),'--registry-id',key]
    return settings


def server_override(bridge, root, app, daily, binding=None):
    settings = _session_settings(bridge,root,app,daily,binding)
    values = ','.join(f'{key}={json.dumps(value,ensure_ascii=False)}' for key,value in settings.items())
    return f'mcp_servers.{bridge.NAME}={{{values},required=false}}'


def native_presence(executable, root, override):
    command = [executable]
    if override is not None:
        command.extend(('-c',override))
    result = subprocess.run(command+['mcp','get','arexon_lite','--json'],cwd=root,
                            capture_output=True,timeout=15,check=False)
    if not result.returncode:
        value = json.loads(result.stdout)
        if (not isinstance(value,dict) or value.get('name')!='arexon_lite' or type(value.get('enabled')) is not bool
            or not isinstance(value.get('transport'),dict)):
            raise ValueError('Invalid native Codex server response')
        return value
    if b'No MCP server named' in result.stderr:
        return None
    raise ValueError('Native Codex could not confirm MCP configuration')


def expected_present(actual, bridge, root, app, daily, *, enabled=True, binding=None):
    expected = _session_settings(bridge,root,app,daily,binding)
    transport = actual.get('transport') if isinstance(actual,dict) else None
    return (isinstance(transport,dict) and actual.get('enabled') is enabled and transport.get('type')=='stdio'
            and all(transport.get(key)==value for key,value in expected.items()))


def consent_pin(bridge, root, app, daily):
    daily = Path(daily).absolute()
    digest = hashlib.sha256(bridge._server_block(root,app,daily,False))
    for file in (daily,daily.with_name('codex_project.py'),daily.with_name('task_support.py'),
                 daily.with_name('project_registry.py'),app/'.arexon-admission.json',app/'.arexon-receipt.json'):
        with file.open('rb') as stream:
            raw=stream.read(2*1024*1024+1)
        if len(raw)>2*1024*1024:
            raise ValueError('Installation identity file exceeds its limit')
        digest.update(hashlib.sha256(raw).digest())
    return digest.hexdigest()


def change_integration(registry, key, enable, *, bridge, adapter, app, executable, confirmed):
    if not confirmed:
        raise ValueError('Explicit owner confirmation is required')
    with registry.edit() as rows:
        entry = registry.get(rows,key)
        mode = entry['mode']
        if mode == 'session' and not enable:
            entry.update(enabled=False,pin=None)
            return 'DISABLED'
        root = assert_root(entry)
        if mode not in ('session','native'):
            raise ValueError('This project is deferred or has its own integration owner')
        if enable:
            adapter.admit(app)
        if mode == 'session':
            binding = (registry.path,key)
            override = server_override(bridge,root,app,Path(adapter.__file__).absolute(),binding)
            existing = native_presence(executable,root,None)
            if existing is not None or not expected_present(native_presence(executable,root,override),
                bridge,root,app,adapter.__file__,binding=binding):
                raise ValueError('Native server conflict or unconfirmed session configuration')
            entry.update(activated=True,enabled=True,pin=consent_pin(bridge,root,app,adapter.__file__))
            return 'ENABLED'
        if bridge.project_root(root) != root:
            raise ValueError('Native registration needs the canonical Git root')
        current = bridge.inspect_registration(root)['registration']
        desired = bridge._server_block(root,app,Path(adapter.__file__).absolute(),False)
        if current == 'ENABLED':
            if bridge.inspect_registration(root, expected=desired)['registration'] != 'ENABLED':
                raise ValueError('Existing native registration does not match this installation')
        if enable and current == 'DISABLED' and native_presence(executable,root,None) is not None:
            raise ValueError('A different native configuration already defines this server')
        require_space(root,4*1024*1024)
        adapter.admit(app)
        try:
            result = bridge.configure('enable' if enable else 'disable',root,app=app,launcher=Path(adapter.__file__).absolute(),
                                      expected=None if enable else desired)
            if result['registration'] != ('ENABLED' if enable else 'DISABLED'):
                raise ValueError('Project registration changed incompletely; inspect the project')
            observed = native_presence(executable,root,None)
            if enable and not expected_present(observed,bridge,root,app,adapter.__file__):
                raise ValueError('Native Codex did not admit the project configuration; review project trust in Codex')
        except (KeyboardInterrupt,OSError,ValueError,subprocess.SubprocessError):
            if enable and current == 'DISABLED':
                rollback = bridge.configure('disable',root,expected=desired)
                if rollback['registration'] != 'DISABLED':
                    raise ValueError('Native exposure was not verified and rollback requires inspection')
            raise
        if not enable and observed is not None:
            raise ValueError('An upstream server still appears after removing the managed configuration')
        return result['registration']


def session_authorizer(path, key, bridge, root, app, daily):
    registry = Registry(path)
    expected = consent_pin(bridge,root,app,daily)
    def allowed(*unused):
        try:
            row = registry.get(registry.read(),key)
            return (row['mode']=='session' and row['enabled'] and row['project']==str(root)
                    and row['pin']==expected and assert_root(row)==root)
        except (OSError,ValueError,TypeError):
            return False
    return allowed


def launch_command(executable, entry, bridge, app, daily, *, plain=False,
                   resume=None, registry=None):
    root = assert_root(entry)
    command = [executable]
    if resume is not None:
        if resume!='--last' and not re.fullmatch(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}',resume):
            raise ValueError('Specify an exact native conversation ID or --last')
        if not plain:
            raise ValueError('Resume an existing conversation with --plain to retain native project scope')
        command += ['resume',resume]
    command += ['--cd',str(root)]
    try:
        if plain:
            existing = native_presence(executable,root,None)
            if existing is not None and existing['enabled']:
                override = f'mcp_servers.{bridge.NAME}.enabled=false'
                observed = native_presence(executable,root,override)
                if observed is not None and observed['enabled']:
                    raise ValueError('The effective AreXoN server is still enabled')
                command += ['-c',override]
        elif entry['mode'] == 'session' and entry['enabled']:
            if app is None or entry['pin'] != consent_pin(bridge,root,app,daily):
                raise ValueError('The installed profile changed; confirm activation again')
            if native_presence(executable,root,None) is not None:
                raise ValueError('Another native configuration already defines this server')
            if registry is None:
                raise ValueError('The session profile requires its registry binding')
            command += ['-c',server_override(bridge,root,app,daily,(registry.path,entry['id']))]
    except (OSError,ValueError,TypeError,KeyError,ImportError,subprocess.SubprocessError):
        if plain:
            raise ValueError('Could not verify a clean AreXoN override. Inspect native MCP settings before resuming.') from None
        print('AreXoN: optional profile unavailable. Starting Codex with its native configuration.',
              file=sys.stderr)
    return command


def main(argv, adapter):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--registry',type=Path,required=True)
    parser.add_argument('--app',type=Path)
    sub = parser.add_subparsers(dest='operation',required=True)
    sub.add_parser('list')
    detect = sub.add_parser('detect')
    detect.add_argument('path',nargs='?',default='.')
    add = sub.add_parser('add', allow_abbrev=False)
    add.add_argument('id')
    add.add_argument('name')
    add.add_argument('root')
    add.add_argument('--mode',choices=('session','native'),default='session')
    for operation in ('enable','disable','launch'):
        action = sub.add_parser(operation)
        action.add_argument('id')
        action.add_argument('--plain' if operation == 'launch' else '--confirm',action='store_true')
        if operation=='launch':
            resume=action.add_mutually_exclusive_group()
            resume.add_argument('--resume',metavar='THREAD')
            resume.add_argument('--resume-last',action='store_true')
    args = parser.parse_args(argv)
    registry = Registry(args.registry)
    try:
        if args.operation == 'list':
            value = registry.read()
        elif args.operation == 'detect':
            value = registry.detect(args.path)
        elif args.operation == 'add':
            value = registry.add(args.id,args.name,args.root,args.mode)
        else:
            app = Path(args.app).resolve() if args.app is not None else None
            bridge = adapter.load('registry_codex_project',adapter.REPO/'tools/codex_project.py')
            executable = 'codex'
            if (args.operation != 'disable' and shutil.which(executable) is None
                    and sys.platform == 'darwin' and app is not None
                    and app.parent.parent == registry.path.parent/'versions'
                    and (adapter.REPO/'tools/macos_codex.py').is_file()):
                client = adapter.load('registry_macos_codex',adapter.REPO/'tools/macos_codex.py')
                executable = client.installed_client(registry.path.parent/'clients') or executable
            if args.operation == 'launch':
                entry = registry.get(registry.read(),args.id)
                command = launch_command(executable,entry,bridge,app,adapter.__file__,plain=args.plain,
                                         resume='--last' if args.resume_last else args.resume,registry=registry)
                return subprocess.call(command,cwd=entry['project'])
            if app is None and (args.operation!='disable' or registry.get(registry.read(),args.id)['mode']!='session'):
                raise ValueError('Supply --app for the admitted installation')
            value = dict(integration=change_integration(registry,args.id,args.operation=='enable',bridge=bridge,
                         adapter=adapter,app=app,executable=executable,confirmed=args.confirm))
        print(json.dumps(value,ensure_ascii=False))
        return 0
    except KeyboardInterrupt:
        print('Interrupted; check project registration before retrying',file=sys.stderr)
        return 130
    except (OSError,ValueError,TypeError,subprocess.SubprocessError) as error:
        print(str(error),file=sys.stderr)
        return 2
