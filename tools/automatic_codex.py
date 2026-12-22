"""Route normal Codex launches through one owner-opted-in enrollment policy."""

from contextlib import contextmanager
import ctypes
import importlib.util
import json
import os
from pathlib import Path
import selectors
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import time
import tomllib
from uuid import uuid4

ENTRY = 'codex-integration.py'
CONTROL = 'codex-control'
SETTINGS = 'codex-integration.json'
BEGIN = b'# BEGIN AreXoN Lite automatic Codex integration\n'
END = b'# END AreXoN Lite automatic Codex integration\n'
LIMIT = 256 * 1024
TRUST_TIMEOUT = 4


def _read_private(path, *, dir_fd=None):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags, dir_fd=dir_fd), 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_nlink != 1 or info.st_size > LIMIT):
            raise ValueError(f'Unsafe automatic integration file: {path.name}')
        body = stream.read(LIMIT+1)
        if len(body) != info.st_size:
            raise ValueError('Automatic integration file changed during read')
        return body


def settings(home):
    try:
        fd = os.open(home/CONTROL,os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            info = os.fstat(fd)
            if info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise ValueError('Unsafe automatic Codex settings directory')
            result = json.loads(_read_private(Path(SETTINGS),dir_fd=fd))
        finally:
            os.close(fd)
    except FileNotFoundError:
        return None
    if (type(result) is not dict or set(result) != {'codex', 'codex_home', 'shell_rc', 'enabled', 'shell_cleaned'}
            or type(result['enabled']) is not bool or type(result['shell_cleaned']) is not bool
            or result['enabled'] and result['shell_cleaned']
            or any(not isinstance(result[key], str) or not Path(result[key]).is_absolute()
                   or not result[key].isprintable() for key in ('codex','codex_home','shell_rc'))):
        raise ValueError('Invalid automatic Codex settings')
    return result


def integration_enabled(home):
    try:
        value = settings(home)
        return bool(value and value['enabled'])
    except (OSError, ValueError):
        return False


def codex_home():
    return Path(os.environ.get('CODEX_HOME') or Path.home()/'.codex').expanduser().absolute()


def shell_configuration(user_home):
    shell = Path(os.environ.get('SHELL') or '/bin/sh').name
    if shell == 'zsh':
        return user_home/'.zshrc'
    if shell == 'bash':
        # Existing login configuration controls whether it reads bashrc.
        for name in ('.bash_profile','.bash_login','.profile'):
            path = user_home/name
            if os.path.lexists(path):
                return path
        return user_home/'.profile'
    raise ValueError('Automatic shell integration is available for bash and zsh')


def _change(directory, owner_name, filename, before, after):
    from arexon.workflows.operations import Change, OwnedChanges

    if before != after:
        with OwnedChanges(str(directory),owner_name,max_files=1,max_bytes=2*LIMIT) as owner:
            plan = owner.plan('setup-'+uuid4().hex,[Change(filename,before,after)])
            if owner.apply(plan)['status'] != 'APPLIED':
                raise ValueError('The owned integration update requires reconciliation')


def _shell_block(home):
    folder = shlex.quote(str(home/'codex-bin'))
    return b'\n'+BEGIN+f'export PATH={folder}:"$PATH"\n'.encode()+END


def _shell_snapshot(path):
    try:
        fd = os.open(path,os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None,None
    with os.fdopen(fd,'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_nlink != 1 or info.st_mode & 0o022 or info.st_size > LIMIT):
            raise ValueError('Unsafe automatic integration shell configuration')
        raw = stream.read(LIMIT+1)
        if len(raw) != info.st_size or os.fstat(stream.fileno()).st_mtime_ns != info.st_mtime_ns:
            raise ValueError('Shell configuration changed during read')
        return raw,info


def _copy_shell_metadata(path, target, info):
    with os.fdopen(os.open(path,os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK),'rb') as source:
        present = os.fstat(source.fileno())
        if _shell_identity(present) != _shell_identity(info):
            raise ValueError('Shell configuration changed before metadata was copied')
        if sys.platform == 'darwin':
            copy = ctypes.CDLL(None,use_errno=True).fcopyfile
            copy.argtypes = [ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_uint]
            copy.restype = ctypes.c_int
            # COPYFILE_METADATA copies the ACL, stat fields and extended attributes.
            if copy(source.fileno(),target.fileno(),None,7):
                raise OSError(ctypes.get_errno(),'Cannot preserve shell metadata')
        else:
            os.fchown(target.fileno(),-1,present.st_gid)
            os.fchmod(target.fileno(),stat.S_IMODE(present.st_mode))
            for attribute in os.listxattr(source.fileno()):
                os.setxattr(target.fileno(),attribute,os.getxattr(source.fileno(),attribute))


def _shell_identity(info):
    return info.st_dev,info.st_ino,info.st_mtime_ns,info.st_size


def _exchange_shell(path, staged):
    libc = ctypes.CDLL(None,use_errno=True)
    if sys.platform == 'darwin':
        exchange = libc.renamex_np
        exchange.argtypes = [ctypes.c_char_p,ctypes.c_char_p,ctypes.c_uint]
        arguments = (os.fsencode(path),os.fsencode(staged),2) # RENAME_SWAP
    else:
        exchange = libc.renameat2
        exchange.argtypes = [ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]
        arguments = (-100,os.fsencode(path),-100,os.fsencode(staged),2) # AT_FDCWD, RENAME_EXCHANGE
    exchange.restype = ctypes.c_int
    if exchange(*arguments):
        raise OSError(ctypes.get_errno(),'Cannot atomically update the shell configuration')


def _shell_state(home, shell_path, enabled):
    before, info = _shell_snapshot(shell_path)
    raw = before or b''
    block = _shell_block(home)
    if BEGIN in raw or END in raw:
        if raw.count(BEGIN) != 1 or raw.count(END) != 1 or raw.count(block) != 1:
            raise ValueError('The owned shell block was edited; review it before changing setup')
        after = raw if enabled else raw.replace(block,b'',1)
    else:
        after = raw+block if enabled else before
    if before == after:
        return
    scratch = Path(tempfile.mkdtemp(prefix='.arexon-shell-',dir=shell_path.parent))
    # After an exchange this path is the original inode, including any late
    # writes from an editor holding it open. Keep it as a private backup.
    staged = scratch/'previous-shell-config'
    exchanged = False
    try:
        fd = os.open(staged,os.O_WRONLY | os.O_CREAT | os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as stream:
            stream.write(after)
            stream.flush()
            if info is not None:
                _copy_shell_metadata(shell_path,stream,info)
            os.fsync(stream.fileno())
            prepared = _shell_identity(os.fstat(stream.fileno()))
        if info is None:
            os.link(staged,shell_path)
        else:
            latest, observed = _shell_snapshot(shell_path)
            if latest != before or observed is None or _shell_identity(observed) != _shell_identity(info):
                raise ValueError('Shell configuration changed before integration')
            _exchange_shell(shell_path,staged)
            exchanged = True
            captured, moved = _shell_snapshot(staged)
            if captured != before or _shell_identity(moved) != _shell_identity(info):
                live = shell_path.lstat()
                if _shell_identity(live) == prepared:
                    _exchange_shell(shell_path,staged)
                    exchanged = False
                raise ValueError('Shell configuration changed during integration')
    finally:
        if not exchanged:
            staged.unlink(missing_ok=True)
            scratch.rmdir()


def _launcher(home, native, *, legacy=False):
    runtime, entry, executable, shim = map(shlex.quote,(
        sys.executable,str(home/ENTRY),native,str(home/'codex-bin/codex')))
    if legacy:
        prepare = (
            f'if [ -x {runtime} ] && [ -f {entry} ] && [ ! -L {entry} ]; then\n'
            f'    {runtime} -I -S -B {entry} prepare "$native" "$@" >/dev/null 2>&1 ||\n'
            "        printf '%s\\n' 'AreXoN enrollment was deferred. Starting native Codex.' >&2\n"
            'fi'
        )
    else:
        prepare = f'''case "${{1-}}" in -h|--help|-V|--version) exec "$native" "$@" ;; esac
if [ "${{AREXON_NATIVE_ONLY-}}" = 1 ]; then
    outcome=disabled
elif [ -x {runtime} ] && [ -f {entry} ] && [ ! -L {entry} ]; then
    if ! outcome=$({runtime} -I -S -B {entry} prepare "$native" "$@" 2>/dev/null); then
        case "$outcome" in untrusted|unavailable) ;; *) outcome=unavailable ;; esac
    fi
else
    outcome=unavailable
fi
case "$outcome" in
    active)
        printf '%s\\n' 'AreXoN Framework: ACTIVE' 'Project integration: OK' >&2 ;;
    untrusted)
        printf '%s\\n' 'AreXoN Framework: INACTIVE' 'Reason: Project folder is not trusted.' \\
            'Trust this folder in Codex to enable automatic AreXoN integration.' \\
            'If Codex asks and you approve, exit and reopen Codex in this folder.' >&2 ;;
    disabled)
        printf '%s\\n' 'AreXoN Framework: INACTIVE' 'Reason: Integration is disabled for this launch or project.' >&2 ;;
    skipped|'')
        ;;
    *)
        printf '%s\\n' 'AreXoN Framework: INACTIVE' 'Reason: Project integration could not be verified. Starting native Codex.' >&2 ;;
esac'''
    return (f'''#!/bin/sh
native={executable}
shim={shim}
if [ ! -x "$native" ] || [ "$native" -ef "$shim" ]; then
    search=${{PATH-}}
    while [ -n "$search" ]; do
        directory=${{search%%:*}}
        case "$search" in *:*) search=${{search#*:}} ;; *) search= ;; esac
        case "$directory" in
            /*)
                alternative="$directory/codex"
                if [ -f "$alternative" ] && [ -x "$alternative" ] && [ ! "$alternative" -ef "$shim" ]; then
                    exec "$alternative" "$@"
                fi ;;
        esac
    done
    printf '%s\\n' 'Codex is no longer available on PATH.' >&2
    exit 127
fi
{prepare}
exec "$native" "$@"
''').encode()


def configure(home, delivery, executable, *, enabled):
    """Own only the installer shell block and installed launcher."""
    if sys.platform not in ('darwin','linux'):
        raise ValueError('Automatic Codex enrollment is not available on this platform')
    current = settings(home)
    if enabled:
        if ':' in str(home/'codex-bin') or not str(home).isprintable():
            raise ValueError('The installation path cannot be safely added to shell PATH')
        delivery.storage(home,1024*1024)
        delivery.storage(Path.home(),1024*1024)
    if current is None and not enabled:
        return
    if current is None:
        if executable is None:
            raise ValueError('Automatic enrollment requires a discovered Codex executable')
        native = Path(executable).absolute()
        if native == home/'codex-bin/codex' or not os.access(native,os.X_OK):
            raise ValueError('Use the original executable supplied by Codex')
        current = {'codex':str(native),'codex_home':str(codex_home()),
                   'shell_rc':str(shell_configuration(Path.home().resolve())),'enabled':False,'shell_cleaned':True}
        control = delivery.private_directory(home/CONTROL,create=True)
        delivery.write_new(control/SETTINGS,delivery.encoded(current))
    shell = Path(current['shell_rc'])
    if (shell.parent != Path.home().resolve()
            or shell.name not in ('.zshrc','.bash_profile','.bash_login','.profile')):
        raise ValueError('Unexpected automatic integration shell scope')
    settings_path = home/CONTROL/SETTINGS
    def record(**changes):
        previous = _read_private(settings_path)
        current.update(changes)
        _change(settings_path.parent,'arexon-codex-enrollment',SETTINGS,previous,delivery.encoded(current))

    if not enabled:
        if current['enabled']:
            record(enabled=False)
        if not current['shell_cleaned']:
            _shell_state(home,shell,False)
            record(shell_cleaned=True)
        return
    if Path(current['codex_home']) != codex_home():
        raise ValueError('Disable the previous Codex home before changing it')
    directory = delivery.private_directory(home/'codex-bin',create=True)
    shim = directory/'codex'
    if any(entry.name!='codex' for entry in directory.iterdir()):
        raise ValueError('Use an installation-owned directory containing only the Codex shim')
    body = _launcher(home,current['codex'])
    if not os.path.lexists(shim):
        delivery.write_new(shim,body,0o700)
    # Keep launchers from the preceding installer valid during update and rollback.
    if _read_private(shim) not in (body,_launcher(home,current['codex'],legacy=True)):
        raise ValueError('The existing Codex launcher is not the owned version')
    if current['shell_cleaned']:
        record(shell_cleaned=False)
    _shell_state(home,shell,True)
    record(enabled=True)


def launch_directory(arguments, current_directory):
    """Return a cwd only for a native local launch whose arguments we know."""
    values = iter(arguments)
    path = None
    for argument in values:
        if argument in ('-C','--cd'):
            if path is not None:
                return None
            path = next(values,'')
            if not path or path.startswith('-'):
                return None
        elif argument.startswith('--cd='):
            if path is not None:
                return None
            path = argument.split('=',1)[1]
            if not path:
                return None
        elif argument in ('--no-daemon','--no-alt-screen'):
            continue
        elif argument == 'resume' and list(values) == ['--last']:
            break
        else:
            return None
    return (current_directory/Path(path or '.').expanduser()).resolve(strict=True)


@contextmanager
def _native_reply_reader(stream):
    fd = stream.fileno()
    if os.name == 'nt':
        # Windows selectors cannot watch a standard anonymous subprocess pipe.
        import msvcrt
        from ctypes import wintypes

        pipe = wintypes.HANDLE(msvcrt.get_osfhandle(fd))
        peek = ctypes.WinDLL('kernel32', use_last_error=True).PeekNamedPipe
        count = wintypes.DWORD()
        peek.argtypes = (wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD,
                         ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD),
                         ctypes.POINTER(wintypes.DWORD))
        peek.restype = wintypes.BOOL

        def read(deadline):
            while (remaining := deadline-time.monotonic()) > 0:
                if not peek(pipe,None,0,None,ctypes.byref(count),None):
                    raise ctypes.WinError(ctypes.get_last_error())
                if count.value:
                    return os.read(fd,min(count.value,65536))
                time.sleep(min(remaining,0.01))
            raise TimeoutError('Codex configuration read timed out')

        yield read
        return

    with selectors.DefaultSelector() as selector:
        selector.register(stream,selectors.EVENT_READ)

        def read(deadline):
            if not selector.select(max(0,deadline-time.monotonic())):
                raise TimeoutError('Codex configuration read timed out')
            return os.read(fd,65536)

        yield read


@contextmanager
def _stdio_rpc(command, cwd, environment, *, mcp=False):
    deadline = time.monotonic()+TRUST_TIMEOUT
    owned_group = os.name=='posix'
    child = subprocess.Popen(command,cwd=cwd,env=environment,bufsize=0,
                             stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                             start_new_session=owned_group)
    try:
        with _native_reply_reader(child.stdout) as read:
            pending = bytearray()

            def request(method, arguments, identifier=None):
                payload = dict(method=method,params=arguments)
                if mcp:
                    payload['jsonrpc'] = '2.0'
                if identifier is not None:
                    payload['id'] = identifier
                encoded = (json.dumps(payload)+'\n').encode()
                if os.name == 'nt' and len(encoded)>1024:
                    raise ValueError('Windows Codex probe path is too long')
                if child.stdin.write(encoded)!=len(encoded):
                    raise ValueError('Could not send the complete Codex probe')
                if identifier is None:
                    return
                while time.monotonic() < deadline:
                    while b'\n' not in pending:
                        data = read(deadline)
                        if not data or len(pending)+len(data) > 4*LIMIT:
                            raise ValueError('Invalid native Codex response')
                        pending.extend(data)
                    raw, _, remaining = pending.partition(b'\n')
                    pending[:] = remaining
                    response = json.loads(raw)
                    if response.get('id') == identifier:
                        return response['result']
                raise TimeoutError('Codex configuration read timed out')

            yield request
    finally:
        mask = signal.pthread_sigmask(signal.SIG_BLOCK,{signal.SIGALRM}) if owned_group else None
        try:
            try:
                child.stdin.close()
                child.stdout.close()
            finally:
                try:
                    child.wait(timeout=0.25)
                except subprocess.TimeoutExpired:
                    try:
                        if owned_group:
                            os.killpg(child.pid,signal.SIGKILL)
                        else:
                            child.kill()
                    except ProcessLookupError:
                        pass
                    child.wait(timeout=1)
        finally:
            if mask is not None:
                signal.pthread_sigmask(signal.SIG_SETMASK,mask)


def read_native_config(executable, cwd, control, *, include_requirements=False):
    """Query the local native App Server without starting a thread or model."""
    environment = dict(os.environ,CODEX_HOME=str(control))
    command = [executable,'app-server','--listen','stdio://']
    with _stdio_rpc(command,cwd,environment) as request:
        request('initialize',{'clientInfo':{'name':'arexon-project-trust','version':'1'}},1)
        request('initialized',{})
        config = request('config/read',{'cwd':str(cwd),'includeLayers':True},2)
        if include_requirements:
            config['requirements'] = request('configRequirements/read',{},3)['requirements']
        return config


def _confirm_support(home, registry, bridge, scope, profile, native, directory, control):
    """Run only the exact owned, scoped endpoint after native admission."""
    root = scope.path
    raw = bridge.owned_server_block(root)
    if raw is None:
        return False
    actual = native['config'].get('mcp_servers',{}).get(bridge.NAME,{})
    if (native['requirements'] is not None or actual.get('enabled') is not True
            or actual.get('environment_id') not in (None,'local')
            or actual.get('cwd') not in (None,str(directory))
            or actual.get('env') or actual.get('env_vars') or actual.get('omit_tools_from')
            or actual.get('enabled_tools') is not None and 'arexon_support' not in actual['enabled_tools']
            or 'arexon_support' in (actual.get('disabled_tools') or ())):
        return False
    for memory in (False,True):
        desired = bridge._server_block(root,home,home/ENTRY,memory,
                                       binding=(scope.durable_identity(),root,registry.path,profile))
        if raw == desired:
            break
    else:
        return False
    expected = tomllib.loads(desired.decode())['mcp_servers'][bridge.NAME]
    if any(actual.get(key)!=expected[key] for key in ('command','args')):
        return False
    scope.check()
    env = {'HOME':str(Path.home()),'PATH':os.defpath,'CODEX_HOME':str(control)}
    with _stdio_rpc([expected['command'],*expected['args']],directory,env,mcp=True) as request:
        request('initialize',{'protocolVersion':'2025-03-26','capabilities':{},
                              'clientInfo':{'name':'arexon-local-startup','version':'1'}},1)
        request('notifications/initialized',{})
        result = request('tools/list',{},2)
    scope.check()
    return any(tool.get('name')=='arexon_support' for tool in result['tools'])


def exact_trust(result, root):
    key = str(root)
    def trust(config):
        return config.get('projects',{}).get(key,{}).get('trust_level')
    layers = result['layers']
    user = [layer['config'] for layer in layers
            if layer['name']['type']=='user' and not layer.get('disabledReason')]
    project_denial = any(layer.get('disabledReason') for layer in layers
                         if layer['name']['type']=='project')
    return (len(user)==1 and trust(user[0])=='trusted'
            and trust(result['config'])=='trusted' and not project_denial)


def bound_transport(home, app, adapter, registry):
    if (not home.is_absolute() or home.resolve(strict=True) != home
            or registry != home/'projects.json' or app.parent.parent != home/'versions'
            or adapter not in (app.parent/'adapter', app.parent/'compatibility')):
        raise ValueError('Invalid installed automatic transport')
    entry = home/ENTRY
    _read_private(entry)
    return home,entry


@contextmanager
def local_exclusions(bridge, root, require_space):
    try:
        bridge.require_local_exclusions(root)
    except ValueError:
        # Only the ordinary checkout's own info/exclude is eligible.
        env = {key:value for key,value in os.environ.items() if not key.startswith('GIT_')}
        env['GIT_OPTIONAL_LOCKS'] = '0'
        git = ['git','-C',str(root)]
        expected = root/'.git'
        git_dir = subprocess.check_output(git+['rev-parse','--absolute-git-dir'],env=env,timeout=3).rstrip(b'\n')
        common = subprocess.check_output(git+['rev-parse','--path-format=absolute','--git-common-dir'],env=env,timeout=3).rstrip(b'\n')
        if (git_dir != os.fsencode(expected) or common != git_dir
                or expected.resolve(strict=True) != expected):
            raise ValueError('Only the local exclusions of an ordinary Git checkout may be amended')
        paths = ('.codex/config.toml','.codex/.arexon-operations/')
        if subprocess.check_output(git+['ls-files','-z','--',*paths],env=env,timeout=3):
            raise ValueError('AreXoN will not configure an indexed project file')
        optional = '.agents/skills/arexon-specialist-and-memory/'
        if not subprocess.check_output(git+['ls-files','-z','--',optional],env=env,timeout=3):
            paths += (optional,)
        from arexon.workflows.operations import Change, OwnedChanges
        require_space(expected/'info',1024*1024)
        with OwnedChanges(str(expected/'info'),'arexon-local-project',max_files=1,max_bytes=2*LIMIT) as owner:
            old = owner._observe('exclude')
            if old is not None and len(old)>LIMIT-256:
                raise ValueError('Git local exclusions exceed the supported size')
            extra = b'\n# AreXoN Lite private project files\n' + b''.join(
                b'/'+os.fsencode(path)+b'\n' for path in paths)
            plan = owner.plan('exclude-'+uuid4().hex,[Change('exclude',old,(old or b'')+extra)])
            if owner.apply(plan)['status'] != 'APPLIED':
                raise ValueError('Local Git exclusions require reconciliation')
            try:
                bridge.require_local_exclusions(root)
                yield
            except BaseException:
                if owner.rollback(plan)['status'] != 'ROLLED_BACK':
                    raise ValueError('Local Git exclusion rollback requires reconciliation')
                raise
        return
    yield


def _reconcile_discovered_skill(registry, bridge, scope, profile):
    """Check opt-in again under the Manager's lock before any optional write."""
    try:
        with registry.edit(write=False) as rows:
            row = registry.get(rows,profile)
            if (row['mode']!='native' or not row['activated'] or row['project']!=str(scope.path)
                    or bridge.inspect_registration(scope.path)['registration']!='ENABLED'):
                return
            scope.check()
            bridge.sync_native_skill(scope.path,True)
    except (OSError,ValueError):
        # Busy and drifting installations are still allowed to launch natively.
        return


def _prepare_project(home, app, adapter, delivery, arguments):
    value = settings(home)
    if value is None or not value['enabled'] or os.environ.get('AREXON_NATIVE_ONLY') == '1':
        return 'disabled'
    if Path(value['codex_home']) != codex_home():
        return 'skipped'
    directory = launch_directory(arguments,Path.cwd())
    if directory is None:
        return 'skipped'
    tools = adapter/'tools'
    registry_code = delivery.module(tools/'project_registry.py')
    bridge = delivery.module(tools/'codex_project.py')
    registry = registry_code.Registry(home/'projects.json')
    result = registry_code.discover_project(registry,bridge,directory)
    root = Path(result['root'])
    profile = result['profile_id']
    if result['status'] == 'REGISTERED':
        row = registry.get(registry.read(),profile)
        if row['mode']!='native' or not row['activated']:
            return 'disabled'
    elif registry_code.rebind_candidate(registry,bridge,root,home,home/ENTRY) is not None:
        return 'unavailable'
    daily = delivery.module(tools/'daily.py')
    daily.admit(app)
    from arexon.policies import ProjectScope
    scope = ProjectScope(root)
    previous = Path.cwd()
    try:
        with scope.activate():
            native = read_native_config(value['codex'],directory,value['codex_home'],include_requirements=True)
            if not exact_trust(native,root):
                return 'untrusted'
            if native['requirements'] is not None:
                return 'unavailable'
            if profile is None:
                if directory!=root and not exact_trust(
                        read_native_config(value['codex'],root,value['codex_home']),root):
                    return 'untrusted'
                scope.check()
                if settings(home) != value:
                    return 'unavailable'
                os.chdir(directory)
                with local_exclusions(bridge,root,registry_code.require_space):
                    registry_code.inline_enroll(registry,root,scope.durable_identity(),bridge=bridge,
                                                adapter=daily,app=app,executable=value['codex'],
                                                confirmed=True,transport=(home,home/ENTRY))
                profile = registry.detect(directory)['id']
                native = read_native_config(value['codex'],directory,value['codex_home'],include_requirements=True)
                if not exact_trust(native,root):
                    return 'untrusted'
            server = native['config'].get('mcp_servers',{}).get(bridge.NAME,{})
            if server.get('enabled') is False:
                return 'disabled'
            confirmed = _confirm_support(home,registry,bridge,scope,profile,native,directory,value['codex_home'])
            if confirmed and not os.path.lexists(root.joinpath(*bridge._SKILL_DIR,'SKILL.md')):
                _reconcile_discovered_skill(registry,bridge,scope,profile)
            return 'active' if confirmed else 'unavailable'
    finally:
        os.chdir(previous)
        scope.close()


def enroll_for_launch(home, app, adapter, delivery, arguments):
    """Report one machine status to the owned shell, which starts native Codex."""
    installed = app.parent.parent == home/'versions' and adapter in (app.parent/'adapter', app.parent/'compatibility')
    if installed and hasattr(delivery, 'release_runtime') and delivery.release_runtime(adapter) != sys.executable:
        code = delivery.run_adapter(adapter, [str(home), str(app), *arguments], entry='automatic_codex.py')
        if code != 0:
            raise PermissionError('Optional project enrollment was deferred')
        return
    outcome = _prepare_project(home,app,adapter,delivery,arguments)
    # Older shims discard stdout and rely on a nonzero status to report deferral.
    print(outcome,flush=True)
    if outcome in ('untrusted','unavailable'):
        raise PermissionError('Optional project enrollment was deferred')

if __name__ == '__main__':
    home, app = map(Path, sys.argv[1:3])
    adapter = Path(__file__).absolute().parents[1]
    spec = importlib.util.spec_from_file_location('arexon_delivery', adapter/'tools/macos_delivery.py')
    delivery = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(delivery)
    _, verified_adapter, manifest = delivery.app_release(home, app)
    if verified_adapter != adapter:
        raise ValueError('Selected enrollment adapter changed')
    delivery.check_adapter(verified_adapter, manifest['adapter'])
    enroll_for_launch(home, app, verified_adapter, delivery, sys.argv[3:])
