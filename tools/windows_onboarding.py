"""Owner-opted-in Windows Codex preparation for private local NTFS projects."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib

from windows_candidate import ProjectConfigFile, _backend, path

PREFIX = 'arexon-win-'


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def project_id(root, identity):
    data = json.dumps([str(root).casefold(),list(identity)],separators=(',',':')).encode()
    return PREFIX+hashlib.sha256(data).hexdigest()[:24]


def exact_server(actual, desired):
    return (isinstance(actual,dict) and actual.get('enabled') is True
            and actual.get('required',False) is False
            and all(actual.get(key)==desired.get(key) for key in ('command','args','cwd'))
            and actual.get('environment_id') in (None,'local')
            and not any(actual.get(key) for key in ('env','env_vars','omit_tools_from'))
            and (actual.get('enabled_tools') is None or 'arexon_support' in actual['enabled_tools'])
            and 'arexon_support' not in (actual.get('disabled_tools') or ()))


def require_git_exclusion(root):
    if not any(os.path.lexists(parent/'.git') for parent in (root,*root.parents)):
        return
    env = {key:value for key,value in os.environ.items() if not key.startswith('GIT_')}
    env['GIT_OPTIONAL_LOCKS']='0'
    git = ['git','-C',str(root)]
    ignored = subprocess.run(git+['check-ignore','-z','--stdin'],input=b'.codex/\0',
                             capture_output=True,env=env,timeout=4)
    indexed = subprocess.run(git+['ls-files','-z','--','.codex'],capture_output=True,env=env,timeout=4)
    require(ignored.returncode==0 and ignored.stdout==b'.codex/\0'
            and indexed.returncode==0 and not indexed.stdout,
            'Keep the untracked .codex directory locally excluded from Git')


def set_config(file, output):
    if output==file.frame:
        return
    if output is None:
        file.remove()
    else:
        file.publish(output)


def endpoint(root, scope, key, state, delivery, bridge):
    args = ['-I','-S','-B',str(delivery),'--state-dir',str(state),'mcp',
            '--project',str(root),'--profile',key,'--identity',*map(str,scope.durable_identity())]
    server = {'command':str(Path(sys.executable).absolute()),'args':args,
              'required':False,'startup_timeout_sec':10}
    body = (f'[mcp_servers.{bridge.NAME}]\n'+''.join(
        f'{field} = {json.dumps(value)}\n' for field,value in server.items())).encode()
    return body, server


def native_control(native, root, automatic):
    return automatic.read_native_config(str(native),root,automatic.codex_home(),include_requirements=True)


def owned_config(root):
    controls = root/'.codex'
    if not os.path.lexists(controls):
        parent = _backend().directory(root,False)
        try:
            try:
                parent.mkdir('.codex')
            except FileExistsError:
                pass
        finally:
            parent.close()
    return ProjectConfigFile(controls/'config.toml',initial=True)


def prepare(state, delivery, modules, native, launch_directory, *, disable=False):
    from arexon.policies import ProjectScope

    _, bridge, _, _ = modules
    if not disable and os.environ.get('AREXON_NATIVE_ONLY')=='1':
        return 'disabled'
    native = path(native)
    require(native.name.casefold()=='codex.exe','An explicit native Codex executable is required')
    binary = _backend().open(native,read=True,source=True)
    try:
        # Keep the admitted executable name bound until the local configuration
        # handshakes return. The launcher owns no Codex account settings.
        root = discover(bridge,launch_directory)
        if root!=launch_directory:
            return 'skipped'
        scope = ProjectScope(root)
        try:
            with scope.activate():
                return prepare_scoped(state,delivery,modules,native,scope,disable)
        finally:
            scope.close()
    finally:
        _backend().close_handle(binary)


def discover(bridge, directory):
    try:
        root = bridge.project_root(directory)
    except ValueError as error:
        if str(error)!='Supply --project-root for a standalone folder':
            raise
        root = bridge.project_root(directory,explicit=True)
    require(root not in (Path.home().resolve(),Path(root.anchor)), 'Choose a project directory')
    return root


def prepare_scoped(state, delivery, modules, native, scope, disable):
    automatic, bridge, registry_module, _ = modules
    root = scope.path
    registry = registry_module.Registry(state/'projects.json')
    key = project_id(root,scope.durable_identity())
    body, server = endpoint(root,scope,key,state,delivery,bridge)
    observation = native_control(native,root,automatic)
    if not automatic.exact_trust(observation,root):
        return 'untrusted'
    if observation['requirements'] is not None:
        return 'unavailable'
    require_git_exclusion(root)
    registry_module.require_space(root,4*1024*1024)
    file = owned_config(root)
    try:
        before = file.frame
        status,_ = bridge._plan(before,'status',None)
        actual = observation['config'].get('mcp_servers',{}).get(bridge.NAME)
        if status=='ENABLED':
            bridge._plan(before,'enable',body)
            require(exact_server(actual,server),'Native Codex does not admit the owned endpoint')
        else:
            require(actual is None,'Native Codex already defines an unrelated MCP server')
        wrote = False
        try:
            with registry.edit() as rows:
                matching = [row for row in rows if Path(row['project'])==root or row['id']==key]
                if matching:
                    entry, = matching
                    require(entry['id']==key and Path(entry['project'])==root and entry['mode']=='native',
                            'Existing project identity or integration mode differs')
                    if not entry['activated'] and not disable:
                        return 'disabled'
                else:
                    entry = dict(id=key,name=root.name,project=str(root),mode='native',
                                 enabled=False,pin=None,activated=False)
                    registry.validate([*rows,entry])
                    rows.append(entry)
                _, after = bridge._plan(before,'disable' if disable else 'enable',body)
                scope.check()
                current = native_control(native,root,automatic)
                require(current==observation,'Effective native configuration changed before the write')
                set_config(file,after)
                wrote = after!=before
                confirmed = native_control(native,root,automatic)
                effective = confirmed['config'].get('mcp_servers',{}).get(bridge.NAME)
                require(automatic.exact_trust(confirmed,root) and confirmed['requirements'] is None
                        and (effective is None if disable else exact_server(effective,server)),
                        'Native Codex did not admit the requested configuration')
                scope.check()
                entry['activated'] = not disable
        except BaseException:
            if wrote:
                set_config(file,before)
            raise
        if not disable:
            # At this point both local records are ready. A broken transport or
            # package renders optional support unavailable, not ACTIVE.
            with automatic._stdio_rpc([server['command'],*server['args']],root,dict(os.environ),mcp=True) as request:
                request('initialize',{'protocolVersion':'2025-03-26','capabilities':{},
                                      'clientInfo':{'name':'arexon-windows-preflight','version':'1'}},1)
                request('notifications/initialized',{})
                tools=request('tools/list',{},2)
                require(any(tool.get('name')=='arexon_support' for tool in tools['tools']),
                        'The owned MCP did not list its support tool')
        return 'disabled' if disable else 'active'
    finally:
        file.close()



def diagnose(state, delivery, modules, native, directory):
    from arexon.policies import ProjectScope

    automatic, bridge, registry_module, _ = modules
    native = path(native)
    require(native.name.casefold()=='codex.exe','An explicit native Codex executable is required')
    binary = _backend().open(native,read=True,source=True)
    try:
        root = discover(bridge,directory)
        require(root==directory, 'Run the qualification observer at the exact project root')
        scope = ProjectScope(root)
        try:
            with scope.activate():
                registry = registry_module.Registry(state/'projects.json')
                key = project_id(root,scope.durable_identity())
                body, server = endpoint(root,scope,key,state,delivery,bridge)
                applied = native_control(native,root,automatic)
                trusted = automatic.exact_trust(applied,root)
                managed = applied['requirements'] is not None
                authorize = registry_module.native_authorizer(registry.path,key,bridge,scope,body)
                bound = authorize()
                actual = applied['config'].get('mcp_servers',{}).get(bridge.NAME)
                admitted = trusted and not managed and bound and exact_server(actual,server)
                support = False
                if admitted:
                    with automatic._stdio_rpc([server['command'],*server['args']],root,
                                              dict(os.environ),mcp=True) as request:
                        request('initialize',{'protocolVersion':'2025-03-26','capabilities':{},
                                              'clientInfo':{'name':'arexon-windows-evidence','version':'1'}},1)
                        request('notifications/initialized',{})
                        support = any(t.get('name')=='arexon_support'
                                      for t in request('tools/list',{},2)['tools'])
                return dict(native_project_trust=trusted,managed_requirements=managed,
                            matching_registration=bound,native_mcp_admitted=admitted,
                            arexon_support=support)
        finally:
            scope.close()
    finally:
        _backend().close_handle(binary)

def serve(state, delivery, modules, app, root, key, identity):
    from arexon.cli.mcp import serve_stdio

    _, bridge, registry_module, daily = modules
    require(os.environ.get('AREXON_NATIVE_ONLY')!='1','Optional AreXoN support is disabled')
    scope = bridge.native_scope(root,identity,root)
    try:
        registry = registry_module.Registry(state/'projects.json')
        require(key==project_id(root,scope.durable_identity()),'Project identity changed')
        body,_ = endpoint(root,scope,key,state,delivery,bridge)
        authorize = registry_module.native_authorizer(registry.path,key,bridge,scope,body)
        require(authorize(),'The owned optional MCP binding is unavailable')
        server = bridge.lite_server(daily,app,root,authorize=authorize,scope=scope)
        return 0 if serve_stdio(server,sys.stdin.buffer,sys.stdout.buffer)['status']=='CLOSED' else 1
    finally:
        scope.close()
