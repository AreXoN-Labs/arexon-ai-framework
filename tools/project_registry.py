"""Owner-local project catalog for the existing Lite Codex registration."""

import argparse
from contextlib import ExitStack, contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib
from uuid import uuid4

if os.name == 'nt':
    from importlib.util import module_from_spec, spec_from_file_location

    _spec = spec_from_file_location('registry_ntfs',Path(__file__).with_name('windows_candidate.py'))
    _ntfs = module_from_spec(_spec)
    _spec.loader.exec_module(_ntfs)
    ProjectRegistryFile = _ntfs.ProjectRegistryFile
else:
    import fcntl


LIMIT = 256 * 1024
MODES = ('session', 'native', 'delegated', 'deferred')


def require_space(directory, peak):
    if shutil.disk_usage(directory).free - (13*peak+9)//10 < 30*2**30:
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
        if os.name == 'nt':
            return self._decode(ProjectRegistryFile.read(self.path))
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
        return self._decode(raw)

    def _decode(self, raw):
        if raw is None:
            return []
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
                or key in identities or os.path.normcase(project) in paths):
                raise ValueError('Invalid or duplicate project identity')
            identities.add(key)
            paths.add(os.path.normcase(project))

    def _encode(self, rows):
        self.validate(rows)
        raw = (json.dumps({'format':1,'projects':rows},ensure_ascii=False,indent=2)+'\n').encode()
        if len(raw)>LIMIT:
            raise ValueError('Registry size limit')
        require_space(self.path.parent,len(raw)+4096)
        return raw

    @contextmanager
    def edit(self, *, write=True, on_failure=None, on_commit=None):
        """Keep publication and exact compensation inside the same writer lock."""
        if os.name == 'nt':
            file = ProjectRegistryFile(self.path,initial=True)
            try:
                rows = self._decode(file.frame)
                original = json.dumps(rows)
                yield rows
                if write and original != json.dumps(rows):
                    file.publish(self._encode(rows))
                if on_commit is not None:
                    on_commit()
            finally:
                file.close()
            return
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
            intended = None
            try:
                yield rows
                if write and original != json.dumps(rows):
                    raw = self._encode(rows)
                    intended = json.dumps(rows)
                    self._publish(raw)
            except BaseException:
                if on_failure is not None or on_commit is not None:
                    observed = json.dumps(self.read())
                    if observed == original:
                        if on_failure is not None:
                            on_failure()
                    elif observed == intended:
                        if on_commit is not None:
                            on_commit()
                    else:
                        raise ValueError('Registry changed during publication; inspect the owned operation evidence')
                raise
            if on_commit is not None:
                on_commit()

    def _publish(self, raw):
        stage = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent,prefix='.projects-',delete=False) as out:
                stage = Path(out.name)
                out.write(raw)
                out.flush()
                os.fsync(out.fileno())
            os.replace(stage,self.path)
            directory = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        finally:
            if stage is not None:
                stage.unlink(missing_ok=True)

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


def directory_status(entry):
    """Observe the registered path without modifying the profile or its data."""
    root = Path(entry['project'])
    try:
        root.lstat()
    except FileNotFoundError:
        # A dangling symlink or escaped parent is an identity error.
        try:
            return 'UNAVAILABLE' if root.resolve() == root else 'IDENTITY_ERROR'
        except (OSError, RuntimeError):
            return 'IDENTITY_ERROR'
    except OSError:
        return 'UNKNOWN'
    try:
        assert_root(entry)
    except (OSError, ValueError, RuntimeError):
        return 'IDENTITY_ERROR'
    return 'AVAILABLE'


def forget_unavailable(registry, key, *, expected_path, confirmed):
    """Forget one unavailable profile and leave every project file untouched."""
    if not confirmed:
        raise ValueError('Explicit confirmation of the selected profile is required')
    with registry.edit() as rows:
        row = Registry.get(rows, key)
        if row['project'] != str(expected_path) or directory_status(row) != 'UNAVAILABLE':
            raise ValueError('The selected profile is no longer unavailable at the expected location')
        rows.remove(row)
    return dict(status='FORGOTTEN', profile_id=key, project_data='PRESERVED')


def rebind_candidate(registry, bridge, root, app, launcher):
    """Recognize the same directory at a new path using its owned native MCP binding."""
    if app is None or launcher is None or not app.is_dir():
        return None
    try:
        identity = notice_identity(root.stat(follow_symlinks=False))
        if identity is None or canonical(root) != root:
            return None
        body = bridge.owned_server_block(root)
        settings = tomllib.loads(body.decode())['mcp_servers'][bridge.NAME]
        arguments = settings['args']
        origin = Path(arguments[arguments.index('--scope-origin') + 1])
        if not origin.is_absolute() or '..' in origin.parts:
            return None
        memory = '--memory' in arguments
        key = arguments[arguments.index('--registry-id') + 1]
        row = registry.get(registry.read(), key)
        if row['mode'] != 'native' or not row['activated']:
            return None
        if directory_status(row) == 'UNAVAILABLE':
            expected = bridge._server_block(Path(row['project']), app, launcher, memory,
                                            binding=(identity, origin, registry.path, key))
            if body != expected:
                return None
            return row
    except (OSError, ValueError, RuntimeError, TypeError, KeyError, IndexError):
        return None
    return None


def discover_project(registry, bridge, path):
    """Describe only the supplied location or its nearest Git root."""
    here = canonical(path)
    known = registry.detect(here)
    known_root = None if known is None else Path(known['project'])
    try:
        root = canonical(bridge.project_root(here))
    except ValueError as error:
        if str(error) != 'Supply --project-root for a standalone folder':
            raise
        root = known_root or here
    if known is not None and known_root.is_relative_to(root):
        return dict(status='REGISTERED', root=str(known_root), profile_id=known['id'])
    return dict(status='UNREGISTERED', root=str(root), profile_id=None)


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


def session_pin(registry, entry, bridge, app, daily, executable):
    root = assert_root(entry)
    binding = (registry.path, entry['id'])
    override = server_override(bridge, root, app, daily, binding)
    if native_presence(executable, root, None) is not None or not expected_present(
            native_presence(executable, root, override), bridge, root, app, daily, binding=binding):
        raise ValueError('Native server conflict or unconfirmed session configuration')
    return consent_pin(bridge, root, app, daily)


def enroll_session(registry, key, name, path, *, bridge, adapter, app, executable, confirmed, create=False):
    """Enroll one named root with one explicit approval and no project MCP writes."""
    if not confirmed:
        raise ValueError('Explicit owner confirmation is required')
    candidate = Path(path).expanduser().absolute()
    if create:
        if '..' in candidate.parts or not candidate.name:
            raise ValueError('Choose an unused direct child of an existing parent')
        parent = candidate.parent.resolve(strict=True)
        if parent != candidate.parent or parent == Path(parent.anchor):
            raise ValueError('Choose an ordinary existing project parent')
        parent_stat = parent.stat(follow_symlinks=False)
        if not stat.S_ISDIR(parent_stat.st_mode):
            raise ValueError('Choose an ordinary existing project parent')
        root = parent / candidate.name
    else:
        root = canonical(candidate)
    entry = dict(id=key, name=name, project=str(root), mode='session', enabled=False, pin=None, activated=False)
    adapter.admit(app)
    with registry.edit() as rows:
        registry.validate([*rows, entry])
        if create:
            require_space(parent, 2 * LIMIT)
            fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                opened = os.fstat(fd)
                if parent.resolve(strict=True) != parent or not os.path.samestat(opened, parent_stat):
                    raise ValueError('Project parent moved before creation')
                os.mkdir(root.name, mode=0o700, dir_fd=fd)
            finally:
                os.close(fd)
        try:
            pin = session_pin(registry, entry, bridge, app, adapter.__file__, executable)
        except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
            if create:
                raise ValueError('Directory created. Project enrollment is incomplete; the directory can be used natively.') from error
            raise
        entry.update(enabled=True, pin=pin, activated=True)
        rows.append(entry)
    return entry


def _reconcile_native_skill(bridge,root,enabled):
    status = bridge.sync_native_skill(root,enabled)
    if status in ('UNAVAILABLE','PRESERVED') and (enabled or os.path.lexists(
            root.joinpath(*bridge._SKILL_DIR,'SKILL.md'))):
        print(f'AreXoN optional project skill: {status}. Native Codex and project settings remain available.',
              file=sys.stderr)
    return status


def change_integration(registry, key, enable, *, bridge, adapter, app, executable, confirmed, transport=None):
    if not confirmed:
        raise ValueError('Explicit owner confirmation is required')
    # A dormant scoped entry still owns the original identity and permissions.
    # Do not recreate it as a different, legacy transport on re-enable.
    if enable:
        profile = registry.get(registry.read(),key)
        if profile['mode'] == 'native' and not profile['activated']:
            scoped = False
            with registry.edit(write=False) as latest:
                profile = registry.get(latest,key)
                root = assert_root(profile)
                if profile['mode']=='native' and not profile['activated']:
                    if not os.path.lexists(root/'.codex/config.toml') and os.path.lexists(root/'.codex/.arexon-operations'):
                        adapter.admit(app)
                        bridge.recover_interrupted_config_move(root)
                    current = bridge.inspect_registration(root)['registration']
                    if current=='ENABLED' or bridge.inactive_policy(root):
                        body = bridge.owned_server_block(root,inactive=True)
                        args = tomllib.loads(body.decode())['mcp_servers'][bridge.NAME]['args']
                        scoped = '--scope-origin' in args
            if scoped:
                return configure_native(registry,key,bridge=bridge,adapter=adapter,app=app,
                    executable=executable,confirmed=confirmed,transport=transport)['integration']
    intended_skill = None
    prepared = None

    def committed():
        if intended_skill is not None:
            _reconcile_native_skill(bridge,*intended_skill)

    def rejected():
        if prepared is None:
            return
        root, identity, operation, before, after = prepared
        if not os.path.samestat(identity,root.stat(follow_symlinks=False)):
            raise ValueError('Project changed; inspect the owned MCP registration')
        bridge.rollback_exact_registration(root,operation,before,after)

    with registry.edit(on_failure=rejected,on_commit=committed) as rows:
        entry = registry.get(rows,key)
        mode = entry['mode']
        if mode == 'session' and not enable:
            entry.update(enabled=False,pin=None)
            return 'DISABLED'
        root = assert_root(entry)
        if mode not in ('session','native'):
            raise ValueError('This project is deferred or has its own integration owner')
        if enable or mode == 'native':
            adapter.admit(app)
        if mode == 'native':
            bridge.recover_interrupted_config_move(root)
        if mode == 'session':
            pin = session_pin(registry, entry, bridge, app, adapter.__file__, executable)
            entry.update(activated=True, enabled=True, pin=pin)
            return 'ENABLED'
        current = bridge.inspect_registration(root)['registration']
        if not enable and current == 'DISABLED':
            if entry['activated']:
                observed = native_presence(executable,root,None)
                if observed is not None and observed['enabled']:
                    raise ValueError('An upstream server still appears with the owned configuration disabled')
            entry['activated'] = False
            if root.joinpath(*bridge._SKILL_DIR,'SKILL.md').is_file():
                adapter.admit(app)
                intended_skill = (root,False)
            return 'DISABLED'
        if not enable and current == 'ENABLED':
            current_body = bridge.owned_server_block(root)
            values = tomllib.loads(current_body.decode())['mcp_servers'][bridge.NAME]
            args = values.get('args', [])
            if '--scope-origin' in args:
                adapter.admit(app)
                from arexon.policies import ProjectScope

                scope = ProjectScope(root)
                try:
                    with scope.activate():
                        origin = Path(args[args.index('--scope-origin') + 1])
                        pin = (scope.durable_identity(), origin, registry.path, key)
                        desired = bridge._server_block(root,app,Path(adapter.__file__).absolute(),
                                                       '--memory' in args,binding=pin)
                        if current_body != desired and transport is not None:
                            desired = bridge._server_block(root,*transport,'--memory' in args,binding=pin)
                        require_space(root,4*1024*1024)
                        before = bridge._registration_bytes(root)
                        _, after = bridge._plan(before,'disable',None)
                        operation = 'disable-'+uuid4().hex
                        prepared = (root,root.stat(follow_symlinks=False),operation,before,after)
                        result = bridge.configure('disable',root,expected=desired,memory='--memory' in args,
                                                  operation_id=operation,expected_bytes=before)
                        observed = native_presence(executable,root,None)
                        if result['registration'] != 'DISABLED' or observed is not None and observed['enabled']:
                            raise ValueError('An upstream server still appears after disabling the managed configuration')
                        entry['activated'] = False
                        intended_skill = (root,False)
                        return 'DISABLED'
                finally:
                    scope.close()
        if bridge.project_root(root) != root:
            raise ValueError('Native registration needs the canonical Git root')
        desired = bridge._server_block(root,app,Path(adapter.__file__).absolute(),False)
        if current == 'ENABLED':
            if bridge.inspect_registration(root, expected=desired)['registration'] != 'ENABLED':
                raise ValueError('Existing native registration does not match this installation')
        if enable and current == 'DISABLED':
            observed = native_presence(executable,root,None)
            if observed is not None and (observed['enabled'] or not bridge.inactive_policy(root)):
                raise ValueError('A different native configuration already defines this server')
        require_space(root,4*1024*1024)
        adapter.admit(app)
        action = 'enable' if enable else 'disable'
        before = bridge._registration_bytes(root)
        _, after = bridge._plan(before,action,desired)
        operation = action+'-'+uuid4().hex
        if before != after:
            prepared = (root,root.stat(follow_symlinks=False),operation,before,after)
        result = bridge.configure(action,root,app=app,launcher=Path(adapter.__file__).absolute(),
                                  expected=None if enable else desired,operation_id=operation,expected_bytes=before)
        if result['registration'] != ('ENABLED' if enable else 'DISABLED'):
            raise ValueError('Project registration changed incompletely; inspect the project')
        observed = native_presence(executable,root,None)
        if enable and not expected_present(observed,bridge,root,app,adapter.__file__):
            raise ValueError('Native Codex did not admit the project configuration; review project trust in Codex')
        if not enable:
            if observed is not None and observed['enabled']:
                raise ValueError('An upstream server still appears after disabling the managed configuration')
            entry['activated'] = False
        intended_skill = (root,enable)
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



def native_authorizer(path, key, bridge, scope, expected):
    def allowed(*unused):
        try:
            row = Registry.get(Registry(path).read(), key)
            if row['mode'] != 'native' or not row['activated'] or row['project'] != str(scope.path):
                return False
            with scope.activate():
                return bridge.inspect_registration(scope.path, expected=expected)['registration'] == 'ENABLED'
        except (OSError, ValueError):
            return False
    return allowed


def configure_native(registry, key, *, bridge, adapter, app, executable, confirmed, memory=None,
                     destination=None, enrollment=None, transport=None):
    """Enable or rebind one explicitly selected native profile, retaining the existing registry schema."""
    if not confirmed:
        raise ValueError('Explicit owner confirmation is required')
    adapter.admit(app)
    try:
        from arexon.policies import ProjectScope
    except ImportError:
        raise ValueError('This admitted runtime does not support native project binding') from None

    transport_app, launcher = transport or (app, Path(adapter.__file__).absolute())
    cleanup = ExitStack()
    skill_args = None
    outcome = None

    def committed():
        if skill_args is None:
            return
        root, identity = skill_args
        confirmed_scope = None
        try:
            confirmed_scope = ProjectScope(root)
            with confirmed_scope.activate():
                if confirmed_scope.durable_identity() == identity:
                    outcome['skill'] = _reconcile_native_skill(bridge,root,True)
        except (OSError,ValueError):
            print('AreXoN optional project skill could not be reconciled.',file=sys.stderr)
        finally:
            if confirmed_scope is not None:
                confirmed_scope.close()

    with registry.edit(on_failure=lambda: cleanup.__exit__(*sys.exc_info()), on_commit=committed) as rows:
        if enrollment is None:
            row = Registry.get(rows, key)
        else:
            row, expected_identity = enrollment
            registry.validate([*rows, row])
            rows.append(row)
        if row['mode'] != 'native':
            raise ValueError('Only a native profile can be bound here')
        old = Path(row['project'])
        root = assert_root(row) if destination is None else canonical(destination)
        if destination is not None:
            if not row['activated'] or root == old:
                raise ValueError('An activated native profile at a previous location is required')
            if os.path.lexists(old) or any(r['project'] == str(root) for r in rows):
                raise ValueError('Old folder still exists or destination belongs to another profile')
        scope = ProjectScope(root)
        try:
            with scope.activate():
                observed_identity = scope.durable_identity()
                if enrollment is not None and observed_identity != expected_identity:
                    raise ValueError('Project identity changed since discovery')
                bridge.recover_interrupted_config_move(root)
                origin = old
                before = None
                if destination is not None:
                    body = bridge.owned_server_block(root)
                    settings = tomllib.loads(body.decode())['mcp_servers'][bridge.NAME]
                    args = settings.get('args', [])
                    try:
                        origin = Path(args[args.index('--scope-origin') + 1])
                    except (ValueError, IndexError, TypeError):
                        raise ValueError('A previously qualified project binding is required') from None
                    if not origin.is_absolute() or '..' in origin.parts:
                        raise ValueError('Invalid previous project origin')
                    memory = '--memory' in args
                    before = bridge._server_block(old, transport_app, launcher, memory,
                                binding=(observed_identity, origin, registry.path, key))
                parked_profile = destination is None and not row['activated'] and bridge.inactive_policy(root)
                interrupted = None
                if destination is None and not row['activated'] and not parked_profile:
                    if bridge.inspect_registration(root)['registration'] == 'ENABLED':
                        pending = bridge.owned_server_block(root)
                        args = tomllib.loads(pending.decode())['mcp_servers'][bridge.NAME]['args']
                        if '--scope-origin' in args:
                            candidate = Path(args[args.index('--scope-origin') + 1])
                            resumed_memory = '--memory' in args
                            exact = bridge._server_block(root,transport_app,launcher,resumed_memory,
                                binding=(observed_identity,candidate,registry.path,key))
                            if (pending == exact and candidate.is_absolute() and '..' not in candidate.parts
                                    and any(bridge.interrupted_enrollment(root,prefix,exact)
                                            for prefix in ('resume-','native-'))):
                                interrupted = (candidate, resumed_memory)
                if (destination is None and enrollment is None and not row['activated']
                        and not parked_profile and interrupted is None
                        and bridge.inspect_registration(root)['registration'] == 'ENABLED'):
                    raise ValueError('Active configuration has no matching interrupted registration; review project settings')
                if interrupted is not None:
                    origin, remembered_memory = interrupted
                    if memory is None:
                        memory = remembered_memory
                if parked_profile:
                    parked = bridge.owned_server_block(root,inactive=True)
                    args = tomllib.loads(parked.decode())['mcp_servers'][bridge.NAME]['args']
                    try:
                        origin = Path(args[args.index('--scope-origin') + 1])
                    except (ValueError,IndexError,TypeError):
                        raise ValueError('A previously qualified project binding is required') from None
                    if not origin.is_absolute() or '..' in origin.parts:
                        raise ValueError('Invalid previous project origin')
                    if memory is None:
                        memory = '--memory' in args
                memory = bool(memory)
                state = root / '.arexon-session/memory'
                retained_memory = memory and any(os.path.lexists(state / name)
                                                  for name in ('memory.json', 'memory.json.previous'))
                if not parked_profile and interrupted is None and destination is None and not row['activated'] and retained_memory:
                    # Preserve a renamed project's existing memory identity
                    # after disable without storing a second binding registry.
                    origins = set()
                    scoped_history = False
                    for body in bridge.prior_disabled_blocks(root):
                        settings = tomllib.loads(body.decode())['mcp_servers'][bridge.NAME]
                        args = settings.get('args', [])
                        if '--scope-origin' not in args or '--memory' not in args:
                            continue
                        scoped_history = True
                        earlier = Path(args[args.index('--scope-origin') + 1])
                        if not earlier.is_absolute() or '..' in earlier.parts:
                            continue
                        exact = bridge._server_block(root, transport_app, launcher, '--memory' in args,
                                    binding=(observed_identity, earlier, registry.path, key))
                        if body == exact:
                            origins.add(earlier)
                    if len(origins) > 1:
                        raise ValueError('Several memory origins match the current registration history')
                    if origins:
                        origin, = origins
                    elif scoped_history:
                        raise ValueError('Previous memory binding cannot be verified; leave existing memory intact')
                if retained_memory:
                    scope.origin = origin
                    _verify_retained_memory(adapter, root, state)
                require_space(root,4*1024*1024)
                pin = (observed_identity, origin, registry.path, key)
                desired = bridge._server_block(root, transport_app, launcher, memory, binding=pin)
                expected = tomllib.loads(desired.decode())['mcp_servers'][bridge.NAME]
                if row['activated'] and destination is None:
                    # An activated legacy row may predate scoped admission. Do
                    # not use it to authorize a new registration before commit.
                    if bridge.owned_server_block(root) != desired:
                        raise ValueError('Disable the earlier registration before native enrollment')
                # Consume the current effective native client configuration before
                # writing. Do not mask an unrelated configuration of this name.
                existing = native_presence(executable, root, None)
                if destination is not None and existing is None:
                    raise ValueError('Native Codex did not admit the previous scoped registration. Confirm trust for the destination.')
                if existing is not None:
                    parked = bridge.inactive_policy(root)
                    body = bridge.owned_server_block(root,inactive=parked)
                    previous_settings = tomllib.loads(body.decode())['mcp_servers'][bridge.NAME]
                    comparable = dict(existing,enabled=True) if parked and not existing['enabled'] else existing
                    if not _matches_native(comparable, previous_settings) or parked and existing['enabled']:
                        raise ValueError('Different effective Codex configuration is present')
                recovering = interrupted is not None
                operation = None
                if destination is not None:
                    original = dict(row)
                    original_config = bridge._registration_bytes(root)
                    operation = 'rebind-' + uuid4().hex

                    def recover_rebind(exc_type, *_):
                        if exc_type is None:
                            return
                        current = Registry.get(registry.read(), key)
                        if current == dict(original, project=str(root)):
                            return
                        if current != original:
                            raise ValueError('Profile changed during rebind. Inspect its owned registration.')
                        recovery = ProjectScope(root)
                        try:
                            with recovery.activate():
                                if recovery.durable_identity() != observed_identity:
                                    raise ValueError('Project moved again. Inspect its owned registration.')
                                bridge.rollback_registration(root, operation, original_config, before, desired)
                        finally:
                            recovery.close()

                    cleanup.push(recover_rebind)
                if parked_profile:
                    operation = 'resume-' + uuid4().hex
                    dormant = bridge._registration_bytes(root)
                    original = dict(row)
                    restored_before_unlock = False
                    def restore_dormant(exc_type, *_):
                        if exc_type is None or restored_before_unlock:
                            return
                        current = Registry.get(registry.read(),key)
                        if current == dict(original,activated=True):
                            return
                        if current != original:
                            raise ValueError('Profile changed; inspect the owned MCP registration')
                        recovery = ProjectScope(root)
                        try:
                            with recovery.activate():
                                if recovery.durable_identity()!=observed_identity:
                                    raise ValueError('Project changed; inspect the owned MCP registration')
                                bridge.rollback_dormant_activation(root,operation,dormant,desired)
                        finally:
                            recovery.close()
                    cleanup.push(restore_dormant)
                if enrollment is not None:
                    prefix = 'inline-' + hashlib.sha256(desired).hexdigest()[:20] + '-'
                    operation = prefix + uuid4().hex[:16]
                    controls = root / '.codex'
                    require_space(registry.path.parent, 2 * LIMIT)
                    if os.path.lexists(controls):
                        if controls.is_symlink() or not controls.is_dir():
                            raise ValueError('Project configuration path is redirected')
                        require_space(controls,4*1024*1024)
                    bridge.require_local_exclusions(root, memory=memory)
                    if bridge.inspect_registration(root)['registration'] != 'DISABLED':
                        recovering = bridge.interrupted_enrollment(root, prefix, desired)
                        if not recovering:
                            raise ValueError('Preserve the existing project MCP registration')

                    def recover(exc_type, *_):
                        if exc_type is None or any(current == row and current['activated'] for current in registry.read()):
                            return
                        if any(current['project'] == str(root) for current in registry.read()):
                            raise ValueError('Project registry changed; inspect the owned MCP registration')
                        recovery = ProjectScope(root)
                        try:
                            with recovery.activate():
                                if recovery.durable_identity() != expected_identity:
                                    raise ValueError('Project moved; inspect the owned MCP registration')
                                outcome = bridge.configure('disable', root, expected=desired, memory=memory)
                                if outcome['registration'] != 'DISABLED':
                                    raise ValueError('Enrollment rollback requires inspection')
                        finally:
                            recovery.close()

                    cleanup.push(recover)
                elif operation is None and not recovering:
                    operation = 'native-' + uuid4().hex
                    initial = bridge._registration_bytes(root)
                    _, proposed = bridge._plan(initial,'enable',desired)

                    def restore_initial(exc_type, *_):
                        if exc_type is None or initial == proposed:
                            return
                        recovery = ProjectScope(root)
                        try:
                            with recovery.activate():
                                if recovery.durable_identity()!=observed_identity:
                                    raise ValueError('Project changed; inspect the owned MCP registration')
                                bridge.rollback_exact_registration(root,operation,initial,proposed)
                        finally:
                            recovery.close()
                    cleanup.push(restore_initial)
                if parked_profile:
                    before_write = dormant
                elif destination is not None:
                    before_write = original_config
                elif enrollment is None and not recovering:
                    before_write = initial
                else:
                    before_write = bridge._registration_bytes(root)
                try:
                    status = (dict(registration='ENABLED') if recovering and bridge.owned_server_block(root)==desired else
                              bridge.configure('enable', root, app=transport_app, launcher=launcher, memory=memory,
                                               binding=pin, replace=before, operation_id=operation, expected_bytes=before_write))
                    if status['registration'] != 'ENABLED':
                        raise ValueError('Could not complete the owned MCP registration. Check project operation evidence.')
                    native = native_presence(executable, root, None)
                    if native is None and enrollment is not None:
                        raise ValueError('Native Codex did not admit the project MCP configuration.\n'
                                         + project_trust_help(root) + '\nRerun the same enrollment command after trusting it. '
                                         'If it is already trusted, check the effective Codex configuration and policies.')
                    if not _matches_native(native, expected):
                        raise ValueError('Native Codex did not admit the expected scoped MCP registration. '
                                         'Check project trust and the effective MCP settings.')
                except BaseException:
                    if parked_profile:
                        bridge.rollback_dormant_activation(root,operation,dormant,desired)
                        restored_before_unlock = True
                    raise
                row['project'] = str(root)
                row['activated'] = True
                skill_args = (root, observed_identity)
                outcome = dict(integration='ENABLED', memory=memory, project=str(root), skill='UNAVAILABLE')
                return outcome
        finally:
            scope.close()


def _verify_retained_memory(adapter, root, state):
    from arexon.cli.local import ACTOR, CONFIG, POLICY
    from arexon.context.workspace_memory import WorkspaceMemory
    from arexon.contracts.validation import identity

    project = adapter._catalog_project(root)
    permission_scope = identity(dict(project=project['project_id'], purpose='explicit-workspace-facts-v1',
                                     policy=POLICY, owner=ACTOR))
    store = WorkspaceMemory(project, root, state, owner=ACTOR, permission_scope=permission_scope,
                            source_paths=(), actor=ACTOR, policy_digest=POLICY, config_digest=CONFIG)
    store.verify_storage_binding()


def _matches_native(actual, settings):
    transport = actual.get('transport') if isinstance(actual, dict) else None
    return (isinstance(transport, dict) and actual.get('enabled') is True and transport.get('type') == 'stdio'
            and transport.get('command') == settings['command'] and transport.get('args') == settings['args']
            and transport.get('cwd') == settings.get('cwd'))


def inline_enroll(registry, path, identity, *, bridge, adapter, app, executable, confirmed, transport=None):
    if not confirmed:
        raise ValueError('Explicit owner confirmation is required')
    root = canonical(path)
    detected = discover_project(registry, bridge, Path.cwd())
    if detected != dict(status='UNREGISTERED', root=str(root), profile_id=None):
        raise ValueError('The current Codex directory no longer matches an unregistered project')
    key = 'project-' + hashlib.sha256(os.fsencode(root)).hexdigest()[:16]
    entry = dict(id=key, name=root.name[:120], project=str(root), mode='native',
                 enabled=False, pin=None, activated=False)
    return configure_native(registry, key, bridge=bridge, adapter=adapter, app=app,
                            executable=executable, confirmed=confirmed, enrollment=(entry, tuple(identity)),
                            transport=transport)


def notice_identity(info):
    # The notice does not load the admitted application. Enrollment compares
    # these values to the policy layer's durable identity on the held directory.
    birth = getattr(info, 'st_birthtime_ns', None)
    if birth is None and hasattr(info, 'st_birthtime'):
        birth = int(info.st_birthtime * 1_000_000_000)
    if birth is None or info.st_ino <= 0 or not stat.S_ISDIR(info.st_mode):
        return None
    return (info.st_dev, info.st_ino, birth)


def project_trust_help(root):
    table = '[projects.' + json.dumps(str(root), ensure_ascii=False) + ']'
    return ('Trust this exact folder in Codex if you recognize and trust its files. '
            'Choose “Trust and continue” if offered.\n'
            'If no prompt appears and you choose to trust it, edit the Codex user config '
            '(~/.codex/config.toml, or $CODEX_HOME/config.toml when set) yourself. '
            'Set this exact entry, keeping your other settings:\n'
            + table + '\ntrust_level = "trusted"\nThen open a fresh Codex CLI in this folder.')


def startup_notice(registry, bridge, stream, cache, *, launcher=None, app=None):
    """Offer a user command once per observed state without enrolling a project."""
    raw = stream.read(8193)
    if len(raw) > 8192:
        return {}
    event = json.loads(raw)
    if (not isinstance(event,dict) or event.get('hook_event_name') != 'SessionStart'
            or event.get('source') != 'startup' or not isinstance(event.get('cwd'),str)
            or not Path(event['cwd']).is_absolute()):
        return {}
    result = discover_project(registry, bridge, event['cwd'])
    root = Path(result['root'])
    if root in (Path.home().resolve(), Path(root.anchor)):
        return {}
    if result['status'] == 'REGISTERED':
        if not take_notice(registry, cache, root, 'registered'):
            return {}
        name = registry.get(registry.read(), result['profile_id'])['name']
        return {'systemMessage': f'AreXoN project: {name}\nStatus: Existing profile. Its integration settings apply.'}

    moved = rebind_candidate(registry, bridge, root, app, launcher)
    if moved is not None:
        if not take_notice(registry, cache, root, 'rebind'):
            return {}
        return {'systemMessage': f"AreXoN project: {moved['name']}\n"
                "Status: Previous profile found for this directory.\n"
                "Confirm the current folder's native Codex trust, then review and confirm "
                "the existing profile's native rebind. Its memory and project files stay in place."}

    with os.scandir(root) as entries:
        status = 'New project' if next(entries, None) is None else 'Existing project (unregistered)'
    name = ''.join(ch if ch.isprintable() else ' ' for ch in root.name)[:80]
    message = f'AreXoN project: {name}\nStatus: {status}'
    offered = False
    if launcher is not None and app is not None and app.is_dir() and os.name == 'posix':
        binding = notice_identity(root.stat(follow_symlinks=False))
        if binding is not None:
            arguments = [sys.executable, '-I', '-S', '-B', str(launcher), 'projects', '--registry',
                         str(registry.path), '--app', str(app), 'inline-enroll', str(root),
                         '--identity', *map(str, binding), '--confirm']
            if all(value.isprintable() for value in arguments):
                offered = True
                message += '\nSave the complete ! line below before opening a fresh CLI. '
                message += 'This notice is shown once.\n1. ' + project_trust_help(root)
                message += '\n2. In the trusted Codex session, enter this line to approve:\n!' + shlex.join(arguments)
                message += '\n3. Run /mcp verbose and look for arexon_lite and arexon_support. Memory stays off.'
    message += '\nTo skip, ignore this notice. Project Launcher is also available.'
    if not take_notice(registry, cache, root, 'inline' if offered else 'advisory'):
        return {}
    return {'systemMessage': message}


def take_notice(registry, cache, root, state):
    if cache.name != 'native-discovery-notices' or cache.parent != registry.path.parent:
        return False
    registry._parent()
    require_space(cache.parent, 4096)
    fd = os.open(cache, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077 or info.st_nlink != 1:
            return False
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        limit = 256 * 65
        current = os.read(fd, limit + 1)
        if len(current) >= limit or not re.fullmatch(rb'(?:[a-f0-9]{64}\n)*', current):
            return False
        record = hashlib.sha256(state.encode() + b'\0' + os.fsencode(root)).hexdigest().encode() + b'\n'
        return record not in current.splitlines(keepends=True) and os.write(fd, record) == len(record)
    finally:
        os.close(fd)


def launch_command(executable, entry, bridge, app, daily, *, plain=False,
                   resume=None, registry=None):
    root = assert_root(entry)
    command = [executable]
    if resume is not None:
        if resume!='--last' and not re.fullmatch(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}',resume):
            raise ValueError('Specify an exact native conversation ID or --last')
        if not plain and entry['mode']!='native':
            raise ValueError('Resume an existing conversation with --plain to retain native project scope')
        command += ['resume',resume]
    command += ['--cd',str(root)]
    if plain:
        command += ['-c',f'mcp_servers.{bridge.NAME}={{enabled=false,command="/usr/bin/false"}}']
        return command
    try:
        if entry['mode'] == 'session' and entry['enabled']:
            if app is None or entry['pin'] != consent_pin(bridge,root,app,daily):
                raise ValueError('The installed profile changed; confirm activation again')
            if native_presence(executable,root,None) is not None:
                raise ValueError('Another native configuration already defines this server')
            if registry is None:
                raise ValueError('The session profile requires its registry binding')
            command += ['-c',server_override(bridge,root,app,daily,(registry.path,entry['id']))]
    except (OSError,ValueError,TypeError,KeyError,ImportError,subprocess.SubprocessError):
        print('AreXoN: optional profile unavailable. Starting Codex with its native configuration.',
              file=sys.stderr)
    return command


def main(argv, adapter):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--registry',type=Path,required=True)
    parser.add_argument('--app',type=Path)
    parser.add_argument('--delivery-root',type=Path,help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest='operation',required=True)
    sub.add_parser('list')
    sub.add_parser('status')
    forget = sub.add_parser('forget', allow_abbrev=False)
    forget.add_argument('id')
    forget.add_argument('--expected-path', type=Path, required=True)
    forget.add_argument('--confirm', action='store_true')
    detect = sub.add_parser('detect')
    detect.add_argument('path',nargs='?',default='.')
    discover = sub.add_parser('discover', allow_abbrev=False)
    discover.add_argument('path', nargs='?', default='.')
    sub.add_parser('session-start', allow_abbrev=False)
    sub.add_parser('session-start-config', allow_abbrev=False)
    inline = sub.add_parser('inline-enroll', allow_abbrev=False)
    inline.add_argument('root', type=Path)
    inline.add_argument('--identity', type=int, nargs=3, required=True)
    inline.add_argument('--confirm', action='store_true')
    for operation in ('native-enable','native-rebind'):
        native = sub.add_parser(operation, allow_abbrev=False)
        native.add_argument('id')
        native.add_argument('--confirm', action='store_true')
        if operation == 'native-enable':
            native.add_argument('--memory', action='store_true', default=None)
        else:
            native.add_argument('destination', type=Path)
    enroll = sub.add_parser('enroll', allow_abbrev=False)
    for name in ('id', 'name', 'root'):
        enroll.add_argument(name)
    enroll.add_argument('--create', action='store_true')
    enroll.add_argument('--confirm', action='store_true')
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
        if args.operation == 'session-start-config':
            registry._parent()
            command = [str(Path(sys.executable).absolute()), '-I', '-S', '-B', str(Path(adapter.__file__).absolute()),
                       'projects', '--registry', str(registry.path)]
            if args.app is not None:
                command.extend(['--app', str(args.app.resolve(strict=True))])
            command.append('session-start')
            value = {'hooks': {'SessionStart': [
                {'matcher': 'startup', 'hooks': [{'type': 'command', 'command': shlex.join(command), 'timeout': 1}]}
            ]}}
            print(json.dumps(value, ensure_ascii=False))
            return 0
        if args.operation == 'session-start':
            try:
                bridge = adapter.load('registry_codex_project',adapter.REPO/'tools/codex_project.py')
                result = startup_notice(registry, bridge, sys.stdin.buffer,
                                        registry.path.with_name('native-discovery-notices'),
                                        launcher=Path(adapter.__file__).absolute(), app=args.app)
            except Exception:
                result = {}
            print(json.dumps(result, ensure_ascii=True))
            return 0
        if args.operation == 'list':
            value = registry.read()
        elif args.operation == 'status':
            value = [dict(row, directory_status=directory_status(row)) for row in registry.read()]
        elif args.operation == 'forget':
            value = forget_unavailable(registry, args.id, expected_path=args.expected_path, confirmed=args.confirm)
        elif args.operation == 'detect':
            value = registry.detect(args.path)
        elif args.operation == 'add':
            value = registry.add(args.id,args.name,args.root,args.mode)
        else:
            app = Path(args.app).resolve() if args.app is not None else None
            bridge = adapter.load('registry_codex_project',adapter.REPO/'tools/codex_project.py')
            if args.operation == 'discover':
                print(json.dumps(discover_project(registry, bridge, args.path), ensure_ascii=False))
                return 0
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
                if args.plain:
                    return subprocess.call(command,cwd=entry['project'],env=dict(os.environ,AREXON_NATIVE_ONLY='1'))
                return subprocess.call(command,cwd=entry['project'])
            if app is None and (args.operation!='disable' or registry.get(registry.read(),args.id)['mode']!='session'):
                raise ValueError('Supply --app for the admitted installation')
            transport = None
            if args.delivery_root is not None and args.operation in ('enable','disable','native-enable','native-rebind'):
                integration = adapter.load('registry_installed_transport',adapter.REPO/'tools/automatic_codex.py')
                transport = integration.bound_transport(args.delivery_root,app,adapter.REPO,registry.path)
            if args.operation in ('native-enable','native-rebind'):
                print(json.dumps(configure_native(registry, args.id, bridge=bridge, adapter=adapter,
                      app=app, executable=executable, confirmed=args.confirm, memory=getattr(args,'memory',False),
                      destination=getattr(args,'destination',None),transport=transport), ensure_ascii=False))
                return 0
            if args.operation == 'inline-enroll':
                value = inline_enroll(registry, args.root, args.identity, bridge=bridge, adapter=adapter,
                                      app=app, executable=executable, confirmed=args.confirm)
                print(json.dumps(value))
                print('Run /mcp verbose in Codex to verify arexon_lite and arexon_support.', file=sys.stderr)
                return 0
            if args.operation == 'enroll':
                entry = enroll_session(registry, args.id, args.name, args.root, bridge=bridge, adapter=adapter,
                                       app=app, executable=executable, confirmed=args.confirm, create=args.create)
                print(json.dumps(dict(id=entry['id'], project=entry['project'], integration='ENABLED'), ensure_ascii=False))
                return 0
            entry = registry.get(registry.read(),args.id)
            if transport is not None and args.operation=='enable' and entry['mode']=='native' and not entry['activated']:
                value = configure_native(registry,args.id,bridge=bridge,adapter=adapter,app=app,
                                         executable=executable,confirmed=args.confirm,transport=transport)
            else:
                value = dict(integration=change_integration(registry,args.id,args.operation=='enable',bridge=bridge,
                                                           adapter=adapter,app=app,executable=executable,
                                                           confirmed=args.confirm,transport=transport))
        print(json.dumps(value,ensure_ascii=False))
        return 0
    except KeyboardInterrupt:
        print('Interrupted; check project registration before retrying',file=sys.stderr)
        return 130
    except (OSError,ValueError,TypeError,subprocess.SubprocessError) as error:
        print(str(error),file=sys.stderr)
        return 2
