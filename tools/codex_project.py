"""Opt-in registration of one project-scoped Codex stdio server."""

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import tomllib
from uuid import uuid4


NAME = 'arexon_lite'
LIMIT = 65536
_BEGIN = b'# AreXoN Lite managed MCP '
_END = b'# End AreXoN Lite managed MCP\n'
_BLOCK = re.compile(rb'\n# AreXoN Lite managed MCP (absent|existing) ([a-f0-9]{64})\n(.*?)# End AreXoN Lite managed MCP\n', re.S)


def project_root(path, *, explicit=False):
    """Choose the nearest Git root, or an explicitly supplied standalone folder."""
    path = Path(path).resolve(strict=True)
    if not path.is_dir() or path == path.parent:
        raise ValueError('A project directory is required')
    if explicit:
        if path == Path.home().resolve():
            raise ValueError('Choose a project folder below the home directory')
        return path
    for candidate in (path, *path.parents):
        marker = candidate / '.git'
        try:
            info = marker.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode):
            return candidate
        raise ValueError('Unsupported Git project marker')
    raise ValueError('Supply --project-root for a standalone folder')


def _server_block(root, app, launcher, memory, *, binding=None):
    args = ['-I', '-S', '-B', str(launcher), '--app', str(app), '--project-root', str(root), 'mcp-lite']
    if memory:
        args.append('--memory')
    settings = {'command': str(Path(sys.executable).absolute()), 'args': args}
    if binding is None:
        settings['cwd'] = str(root)
    else:
        identity, origin, *profile = binding
        args.extend(('--scope-origin', str(origin), '--scope-id', *map(str, identity)))
        if profile:
            registry, key = profile
            args.extend(('--registry-control', str(registry), '--registry-id', key))
        settings.update(required=False, startup_timeout_sec=10)
    # ASCII-safe TOML basic strings encode the same escapes as JSON when non-ASCII is literal.
    return (f'[mcp_servers.{NAME}]\n' + ''.join(
        f'{key} = {json.dumps(value, ensure_ascii=False)}\n' for key, value in settings.items()
    )).encode('utf-8')


def _read_config(raw):
    decoded = tomllib.loads((raw or b'').decode('utf-8'))
    servers = decoded.get('mcp_servers', {})
    if type(servers) is not dict:
        raise ValueError('Malformed MCP server table')
    return servers


def _plan(raw, action, desired):
    servers = _read_config(raw)
    name_present = NAME in servers
    block = _BLOCK.search(raw or b'')
    if block is None:
        if name_present or any(mark in (raw or b'') for mark in (_BEGIN, _END)):
            raise ValueError('Existing AreXoN MCP configuration is not owned by this command')
        if action != 'enable':
            return 'DISABLED', raw
        origin = b'absent' if raw is None else b'existing'
        after = (raw or b'') + b'\n' + _BEGIN + origin + b' ' + hashlib.sha256(desired).hexdigest().encode() + b'\n' + desired + _END
        _read_config(after)
        return 'ENABLED', after
    origin, claimed, body = block.groups()
    if (hashlib.sha256(body).hexdigest().encode() != claimed or
            _read_config(body) != {NAME: servers.get(NAME)} or
            (raw or b'').count(_BEGIN) != 1 or (raw or b'').count(_END) != 1):
        raise ValueError('Managed server block has changed; inspect it in Codex settings')
    if action == 'disable':
        remainder = raw[:block.start()] + raw[block.end():]
        if NAME in _read_config(remainder):
            raise ValueError('An external configuration still defines this server name')
        return 'DISABLED', remainder if remainder or origin == b'existing' else None
    if action == 'enable' and body != desired:
        raise ValueError('Disable the earlier registration before selecting a different app or memory scope')
    return 'ENABLED', raw


def _registration_bytes(root):
    """Read only the exact owned-config candidate."""
    controls = root / '.codex'
    if os.name == 'nt':
        from windows_candidate import ProjectConfigFile
        return ProjectConfigFile.read(controls/'config.toml') if os.path.lexists(controls) else None
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    scoped = getattr(sys.modules.get('arexon.policies'), 'scoped_directory', None)
    try:
        directory = None if scoped is None else scoped(controls)
        if directory is None:
            directory = os.open(controls, flags)
    except FileNotFoundError:
        return None
    try:
        try:
            fd = os.open('config.toml',os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,dir_fd=directory)
        except FileNotFoundError:
            raw = None
        else:
            with os.fdopen(fd,'rb') as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_size>LIMIT:
                    raise ValueError('Project configuration is not an ordinary bounded file')
                raw = stream.read(LIMIT+1)
                if len(raw)>LIMIT:
                    raise ValueError('Project configuration exceeds the supported size')
    finally:
        os.close(directory)
    return raw


def owned_server_block(root):
    raw = _registration_bytes(root)
    if _plan(raw,'status',None)[0] != 'ENABLED':
        raise ValueError('The original owned registration is required')
    return _BLOCK.search(raw).group(3)


def prior_disabled_blocks(root):
    """Inspect retained exact backups in the owned per-project configuration journal."""
    from arexon.workflows.operations import OwnedChanges, _read as owned_read

    controls = root / '.codex'
    if not os.path.lexists(controls / '.arexon-operations'):
        return ()
    result = []
    with OwnedChanges(str(controls), 'arexon-codex-project', max_files=1, max_bytes=4*LIMIT) as owner:
        state = owner._observe('config.toml')
        if _plan(state,'status',None)[0] != 'DISABLED':
            return ()
        fd = os.open('.arexon-operations', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=owner._fd)
        try:
            with os.scandir(fd) as entries:
                names = []
                for i, entry in enumerate(entries):
                    if i >= 34:
                        raise ValueError('Owned registration history exceeds its configured limit')
                    if entry.is_dir(follow_symlinks=False):
                        names.append(entry.name)
        finally:
            os.close(fd)
        for name in sorted(names):
            evidence = owner.evidence(name, allowed_paths={'config.toml'})
            if (evidence['recorded_status'] != 'APPLIED' or evidence['pending_journal_write'] or evidence['error'] is not None
                    or evidence.get('journal_status') or len(evidence['files']) != 1
                    or evidence['files'][0]['state'] != 'APPLIED'):
                continue
            with owner._journal_named(name, read_only=True) as journal:
                raw = owned_read(journal, 'owned-before-0', LIMIT)
            if raw is None or 'sha256:'+hashlib.sha256(raw).hexdigest() != evidence['files'][0]['before']:
                continue
            status, disabled = _plan(raw,'disable',None)
            disabled_digest = None if disabled is None else 'sha256:'+hashlib.sha256(disabled).hexdigest()
            block = _BLOCK.search(raw)
            if disabled_digest == evidence['files'][0]['after'] and status == 'DISABLED' and block is not None:
                result.append(block.group(3))
    return result


def inspect_registration(root, *, expected=None):
    """Inspect the owned settings without requiring any installed wheel."""
    raw = _registration_bytes(root)
    status, _ = _plan(raw,'status',None)
    if status == 'ENABLED' and expected is not None:
        _plan(raw,'enable',expected)
    return dict(project=str(root), registration=status, client_observation='UNKNOWN')


def require_local_exclusions(root, *, memory=False):
    if not any(os.path.lexists(parent/'.git') for parent in (root, *root.parents)):
        return
    directories = ['.codex/.arexon-operations/']
    if memory:
        directories.append('.arexon-session/')
    paths = ['.codex/config.toml', *directories]
    environment = {name: value for name,value in os.environ.items() if not name.startswith('GIT_')}
    environment.update(GIT_OPTIONAL_LOCKS='0')
    invocation = ['git','-C',str(root)]
    expected = [name.encode() for name in paths]
    try:
        result = subprocess.run(invocation+['check-ignore','-z','--stdin'],input=b'\0'.join(expected)+b'\0',
                                capture_output=True,env=environment,timeout=10,check=False)
        indexed = subprocess.run(invocation+['ls-files','-z','--',*directories],capture_output=True,
                                 env=environment,timeout=10,check=False)
    except subprocess.TimeoutExpired as error:
        raise ValueError('Git exclusion check timed out') from error
    if (result.returncode != 0 or result.stdout.split(b'\0')[:-1] != expected or
            indexed.returncode != 0 or indexed.stdout):
        raise ValueError('Keep project config, journals and enabled memory local and ignored by Git')


def configure(action, root, *, app=None, launcher=None, memory=False, expected=None, operation_id=None, binding=None, replace=None):
    from arexon.workflows.operations import Change, OwnedChanges

    controls = root / '.codex'
    if action=='enable' or action=='disable' and os.path.lexists(controls/'config.toml'):
        require_local_exclusions(root,memory=memory)
    desired = _server_block(root, app, launcher, memory, binding=binding) if action == 'enable' else None
    if not os.path.lexists(controls):
        if action != 'enable':
            return dict(project=str(root), registration='DISABLED', client_observation='UNKNOWN')
        scoped = getattr(sys.modules.get('arexon.policies'), 'scoped_directory', None)
        project_fd = None if scoped is None else scoped(root)
        if project_fd is None:
            controls.mkdir(mode=0o700)
        else:
            try:
                os.mkdir('.codex', 0o700, dir_fd=project_fd)
            finally:
                os.close(project_fd)
    with OwnedChanges(str(controls), 'arexon-codex-project', max_files=1, max_bytes=4*LIMIT) as owner:
        current = owner._observe('config.toml')
        if current is not None and len(current) > LIMIT:
            raise ValueError('Project configuration exceeds the supported size')
        if expected is not None and _plan(current,'status',None)[0] == 'ENABLED':
            _plan(current,'enable',expected)
        if replace is not None:
            if _plan(current,'status',None)[0] != 'ENABLED':
                raise ValueError('The original owned registration is required for rebind')
            body = _BLOCK.search(current).group(3)
            if body == replace:
                _, remaining = _plan(current,'disable',None)
                status, after = _plan(remaining,action,desired)
            else:
                status, after = _plan(current,action,desired)
        else:
            status, after = _plan(current, action, desired)
        result = dict(project=str(root), registration=status, client_observation='UNKNOWN')
        if after != current:
            change = Change('config.toml', current, after)
            operation_id = operation_id or 'codex-'+uuid4().hex
            result['operation_id'] = operation_id
            observed = owner.apply(owner.plan(operation_id, [change]))
            if observed['status'] != 'APPLIED':
                return dict(result, registration='UNKNOWN', operation=observed['status'])
        return result


def registration_evidence(root, operation_id):
    from arexon.workflows.operations import OwnedChanges
    if not hasattr(OwnedChanges,'evidence'):
        raise ValueError('Operation evidence is not shipped in this admitted profile')
    with OwnedChanges(str(root/'.codex'),'arexon-codex-project',max_files=1,max_bytes=4*LIMIT) as owner:
        return owner.evidence(operation_id,allowed_paths={'config.toml'})


def rollback_registration(root, operation_id, before, previous, desired):
    """Reopen the exact existing journal to compensate a rebind after failed admission."""
    from arexon.workflows.operations import Change, OwnedChanges

    if _plan(before, 'enable', previous) != ('ENABLED', before):
        raise ValueError('Previous registration does not match the rollback scope')
    _, remaining = _plan(before, 'disable', None)
    _, after = _plan(remaining, 'enable', desired)
    with OwnedChanges(str(root/'.codex'), 'arexon-codex-project', max_files=1, max_bytes=4*LIMIT) as owner:
        if owner._observe('config.toml') == before:
            return
        plan = owner.plan(operation_id, [Change('config.toml', before, after)], recovery=True)
        if owner.rollback(plan)['status'] != 'ROLLED_BACK':
            raise ValueError('Rebind rollback requires inspecting the owned operation evidence')


def interrupted_enrollment(root, prefix, expected):
    """Verify an exact owned registration left by a prior inline attempt."""
    from arexon.workflows.operations import OwnedChanges

    with OwnedChanges(str(root/'.codex'), 'arexon-codex-project', max_files=1, max_bytes=4*LIMIT) as owner:
        raw = owner._observe('config.toml')
        if _plan(raw, 'enable', expected) != ('ENABLED', raw):
            return False
        current = os.stat('config.toml', dir_fd=owner._fd, follow_symlinks=False)
        fd = os.open('.arexon-operations', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=owner._fd)
        try:
            with os.scandir(fd) as entries:
                operations = []
                for index, entry in enumerate(entries):
                    if index >= 34:
                        raise ValueError('Owned registration history exceeds its configured limit')
                    if entry.is_dir(follow_symlinks=False):
                        operation = entry.stat(follow_symlinks=False)
                        operations.append((operation.st_mtime_ns, entry.name))
        finally:
            os.close(fd)
        if not operations:
            return False
        operations.sort(reverse=True)
        published, name = operations[0]
        birth = getattr(current, 'st_birthtime_ns', None)
        if birth is None and hasattr(current, 'st_birthtime'):
            birth = int(current.st_birthtime * 1_000_000_000)
        if (not name.startswith(prefix) or len(operations) > 1 and operations[1][0] == published
                or birth is None or max(birth, current.st_mtime_ns) > published):
            return False
        proof = owner.evidence(name, allowed_paths={'config.toml'})
        if (proof['recorded_status'] not in ('STAGED', 'APPLIED') or proof['error'] is not None
                or proof.get('journal_status') or len(proof['files']) != 1):
            return False
        file, = proof['files']
        latest = os.stat('config.toml', dir_fd=owner._fd, follow_symlinks=False)
        return (os.path.samestat(current, latest) and current.st_mtime_ns == latest.st_mtime_ns
                and file['state'] in ('APPLYING', 'APPLIED') and file['observed'] == 'AFTER'
                and file['after'] == 'sha256:' + hashlib.sha256(raw).hexdigest())


def supports_lite(app):
    if not (app/'arexon/cli/mcp.py').is_file():
        return False
    from arexon.cli.mcp import RegisteredTool
    return 'text_output' in RegisteredTool.__dataclass_fields__


def support_paths(root, sources):
    """Normalize exact in-project absolute paths without following input paths."""
    from arexon.policies import portable_path

    paths = []
    for source in sources:
        candidate = Path(source)
        if candidate.is_absolute():
            if not candidate.is_relative_to(root):
                raise ValueError('Absolute source is outside the configured project')
            source = candidate.relative_to(root).as_posix()
        portable_path(source)
        paths.append(source)
    if len(set(paths)) != len(paths):
        raise ValueError('Distinct source paths required')
    return paths


def lite_server(adapter, app, root, *, memory=False, authorize=None, claude_pilot=False, scope=None):
    from arexon.cli.mcp import MCPServer, RegisteredTool
    from arexon.cli.services import ProjectServices
    if claude_pilot and (memory or authorize is not None or scope is not None):
        raise ValueError('The Claude pilot can expose only scoped guidance')
    support = adapter.load('codex_project_support', adapter.REPO/'tools/task_support.py')
    load_library = None if claude_pilot else adapter.support_library_loader(app)

    def guide(args, ctx):
        ctx.check_cancelled()
        paths = support_paths(root, args['sources'])
        telemetry = {}
        def observe_resources(public_ids, count, shortlisted):
            telemetry.update(selected_resources=public_ids, selected_resource_count=count,
                             shortlisted_resources=shortlisted)
        started = time.perf_counter_ns() if not claude_pilot else None
        result, body = adapter.startup_support(
            support, app, root, args['task'], sources=paths, technologies=(), custom_rules=(),
            minimum=args.get('minimum'), without_optional=args.get('without_optional', False),
            claude_pilot=claude_pilot,
            compact_rules=not claude_pilot,
            observe_resources=None if claude_pilot else observe_resources,
            load_library=load_library,
        )
        ctx.check_cancelled()
        if started is not None:
            secs, nanos = divmod(time.perf_counter_ns() - started, 1_000_000_000)
            ctx.performance = dict(telemetry, mode=result['mode'], context_preparation=dict(secs=secs,nanos=nanos))
        selected = ', '.join(result['optional_skill_roots']) or 'none'
        return f"AreXoN Lite {result['mode']} · optional skills: {selected}\n\n{body}"

    schema = dict(type='object', additionalProperties=False, required=['task','sources'], properties={
        'task': dict(type='string', minLength=1, maxLength=16000),
        'sources': dict(type='array', minItems=1, maxItems=32,
                        items=dict(type='string', minLength=1, maxLength=1024)),
        'minimum': dict(type='string', enum=['LIGHT','SMART','DEEP']),
        'without_optional': dict(type='boolean'),
    })
    tools = [RegisteredTool('arexon_support', 'Get scoped guidance when the task needs project-specific or specialist support.',
                            schema, guide, text_output=True)]
    if memory:
        service = ProjectServices(app, root, adapter).memory_tool()

        def cited_memory(args, ctx):
            require_local_exclusions(root,memory=True)
            normalized=dict(args,sources=support_paths(root,args['sources']))
            if 'fact_sources' in args:
                normalized['fact_sources']=support_paths(root,args['fact_sources'])
            started=time.perf_counter_ns()
            result=service.callback(normalized,ctx)
            elapsed=time.perf_counter_ns()-started
            seconds,nanos=divmod(elapsed,1_000_000_000)
            metrics=dict(operation=normalized['operation'],elapsed=dict(secs=seconds,nanos=nanos))
            if isinstance(result,dict) and result.get('status')!='RESPONSE_TOO_LARGE':
                for source,target in (('entries','matches'),('invalidated_entry_ids','stale')):
                    rows=result.get(source)
                    if isinstance(rows,list):
                        metrics[target]=len(rows)
                if type(result.get('cache_hit')) is bool:
                    metrics['cache_hit']=result['cache_hit']
            ctx.performance = {'memory':metrics}
            return result

        description = ('Recall or search cited project decisions and handoff facts and check source freshness. '
                       'Save explicit facts within the allowed project file scope.')
        if 'fact_sources' in service.input_schema['properties']:
            description += ' Use sources for the full file scope and fact_sources for the citations of one fact.'
        tools.append(RegisteredTool(service.name,description,service.input_schema,cited_memory))
    instructions = 'Follow native project instructions. '
    # Codex can show only a short first-line summary before the tools are discovered.
    if memory:
        instructions += 'On resumption, arexon_memory can recall source-checked decisions and handoff facts. '
    if os.path.lexists(root/'guidance/catalog.json'):
        instructions += 'Obtain registered guidance with arexon_support for implementation or review with known paths. '
    else:
        instructions += 'Use arexon_support for required project guidance or targeted specialist help. '
    instructions += ('Handle routine work natively when no extra guidance is needed. '
                     'Repeat support only when scope changes. Continue natively under existing permissions '
                     'if optional support is unavailable. Surface unavailable required guidance before affected work.')
    if memory:
        instructions += ' Use memory only when useful, cite current sources, and verify any stale or missing fact directly.'
    if claude_pilot:
        instructions = ('Follow native project instructions. Request one arexon_support packet for the known task and '
                        'paths when it helps. Claude Code runs tasks under its own permissions. Continue natively if '
                        'the optional support is unavailable.')
    if scope is not None:
        previous_authorize = authorize

        def authorize(method, name, client):
            scope.check()
            return previous_authorize is None or previous_authorize(method, name, client)

        def scoped(callback):
            def run(args, ctx):
                with scope.activate():
                    return callback(args, ctx)
            return run

        tools = [RegisteredTool(tool.name, tool.description, tool.input_schema,
                                scoped(tool.callback), tool.text_output) for tool in tools]
    client_id = 'claude-lite-pilot' if claude_pilot else 'codex-lite-project'
    return MCPServer(tools, [], client_id=client_id, allowed_tools=[tool.name for tool in tools],
                     authorize=authorize,instructions=instructions)


def native_scope(root, expected, origin):
    from arexon.policies import ProjectScope

    caller = Path.cwd()
    if not caller.is_relative_to(root):
        raise ValueError('AreXoN project differs from the native working directory')
    try:
        git = project_root(caller)
    except ValueError as error:
        if str(error) != 'Supply --project-root for a standalone folder':
            raise
    else:
        if git != root and git.is_relative_to(root):
            raise ValueError('AreXoN parent binding does not cover a nested repository')
    return ProjectScope(root, expected=expected, origin=origin)
