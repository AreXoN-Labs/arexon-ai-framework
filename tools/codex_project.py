"""Opt-in registration of one project-scoped Codex stdio server."""

import hashlib
import importlib.util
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
_HEADER = b'[mcp_servers.arexon_lite]\n'
_DISABLED = b'enabled = false # AreXoN Lite transport disabled\n'
_TOOLS = frozenset(('arexon_support', 'arexon_memory', 'arexon_memory_read'))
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
    command = str(Path(sys.executable).absolute())
    versioned = Path(command).is_relative_to(app/'runtimes')
    if launcher == app/'codex-integration.py' and (versioned or os.path.lexists(app/'runtime-anchor.json')):
        spec = importlib.util.spec_from_file_location('arexon_transport_runtime',
                                                       Path(__file__).with_name('runtime_selection.py'))
        selection = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(selection)
        command = selection.transport_command(app, required=versioned)
    settings = {'command': command, 'args': args}
    if binding is None:
        settings['cwd'] = str(root)
    else:
        identity, origin, *profile = binding
        args.extend(('--scope-origin', str(origin), '--scope-id', *map(str, identity)))
        if profile:
            registry, key = profile
            args.extend(('--registry-control', str(registry), '--registry-id', key))
        settings.update(required=False, startup_timeout_sec=10)
    return _encode_server(settings)


def _encode_server(settings):
    return (_HEADER + ''.join(
        f'{key} = {json.dumps(value, ensure_ascii=False)}\n' for key, value in settings.items()
    ).encode('utf-8'))


def _read_config(raw):
    decoded = tomllib.loads((raw or b'').decode('utf-8'))
    servers = decoded.get('mcp_servers', {})
    if type(servers) is not dict:
        raise ValueError('Malformed MCP server table')
    return servers


def _owned_parts(raw, servers, block):
    origin, claimed, body = block.groups()
    effective = servers.get(NAME)
    local = _read_config(body).get(NAME)
    if type(effective) is not dict or type(local) is not dict:
        raise ValueError('The managed transport table is missing')
    if (hashlib.sha256(body).hexdigest().encode() == claimed
            and _read_config(body) == {NAME:effective}
            and raw.count(_BEGIN) == raw.count(_END) == 1
            and 'tools' not in effective and 'enabled' not in effective):
        return origin, body, False, False
    keys = ('command', 'args', 'cwd', 'required', 'startup_timeout_sec')
    transport = {key: local[key] for key in keys if key in local}
    policy = effective.get('tools', {})
    inactive = _DISABLED in body
    effective_transport = {key: value for key, value in effective.items() if key != 'tools'}
    expected = dict(transport, enabled=False) if inactive else transport
    if 'tools' not in effective and not inactive and body != _encode_server(transport):
        raise ValueError('Managed server block has changed; inspect it in Codex settings')
    if (hashlib.sha256(_encode_server(transport)).hexdigest().encode() != claimed
            or effective_transport != expected
            or {k: v for k, v in local.items() if k != 'tools'} != expected
            or type(policy) is not dict
            or any(tool not in _TOOLS or type(value) is not dict or set(value) != {'approval_mode'}
                   or value['approval_mode'] not in ('auto', 'prompt', 'approve', 'writes')
                   for tool, value in policy.items())
            or (raw or b'').count(_BEGIN) != 1 or (raw or b'').count(_END) != 1
            or inactive and not body.startswith(_HEADER + _DISABLED)):
        raise ValueError('Managed server block has changed; inspect it in Codex settings')
    return origin, _encode_server(transport), inactive, 'tools' in effective


def _plan(raw, action, desired):
    servers = _read_config(raw)
    block = _BLOCK.search(raw or b'')
    if block is None:
        if NAME in servers or any(mark in (raw or b'') for mark in (_BEGIN, _END)):
            raise ValueError('Existing AreXoN MCP configuration is not owned by this command')
        if action != 'enable':
            return 'DISABLED', raw
        origin = b'absent' if raw is None else b'existing'
        after = (raw or b'') + b'\n' + _BEGIN + origin + b' ' + hashlib.sha256(desired).hexdigest().encode() + b'\n' + desired + _END
        _read_config(after)
        return 'ENABLED', after
    origin, body, inactive, has_policy = _owned_parts(raw, servers, block)
    contents = block.group(3)
    if action == 'disable' and not inactive:
        if has_policy:
            if not contents.startswith(_HEADER):
                raise ValueError('Cannot disable this native policy without rewriting its settings')
            at = block.start(3) + len(_HEADER)
            after = raw[:at] + _DISABLED + raw[at:]
            _read_config(after)
            return 'DISABLED', after
        remainder = raw[:block.start()] + raw[block.end():]
        return 'DISABLED', remainder if remainder or origin == b'existing' else None
    if action == 'enable':
        if body != desired:
            if has_policy:
                raise ValueError('Native tool permissions remain tied to the previous transport; review them in Codex before rebinding')
            raise ValueError('Disable the earlier registration before selecting a different app or memory scope')
        if inactive:
            at = block.start(3) + len(_HEADER)
            return 'ENABLED', raw[:at] + raw[at+len(_DISABLED):]
    return ('DISABLED' if inactive else 'ENABLED'), raw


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


def owned_server_block(root, *, inactive=False):
    raw = _registration_bytes(root)
    block = _BLOCK.search(raw or b'')
    if block is None:
        raise ValueError('The original owned registration is required')
    _, body, disabled, _ = _owned_parts(raw, _read_config(raw), block)
    if disabled and not inactive:
        raise ValueError('The owned registration is disabled')
    return body


def inactive_policy(root):
    raw = _registration_bytes(root)
    block = _BLOCK.search(raw or b'')
    return block is not None and _owned_parts(raw, _read_config(raw), block)[2]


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
                result.append(_owned_parts(raw, _read_config(raw), block)[1])
    return result


def recover_interrupted_config_move(root):
    """Restore a lost live name only from one exact, unfinished owned move."""
    from arexon.workflows.operations import Change, OwnedChanges, _read as owned_read

    if _registration_bytes(root) is not None:
        return False
    controls = root/'.codex'
    if not os.path.lexists(controls/'.arexon-operations'):
        return False
    with OwnedChanges(str(controls),'arexon-codex-project',max_files=1,max_bytes=4*LIMIT) as owner:
        if owner._observe('config.toml') is not None:
            return False
        fd = os.open('.arexon-operations',os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,dir_fd=owner._fd)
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
        pending = []
        for name in names:
            evidence = owner.evidence(name,allowed_paths={'config.toml'})
            item, = evidence['files']
            with owner._journal_named(name,read_only=True) as journal:
                original = owned_read(journal,'owned-before-0',LIMIT)
                abandoned = owned_read(journal,'owned-after-0',LIMIT)
                staged = owned_read(journal,'after-0',LIMIT)
            status = evidence['recorded_status']
            uncertain = status in ('STAGED','PARTIAL') or evidence['pending_journal_write'] or evidence.get('journal_status')
            if status=='ROLLED_BACK' and not uncertain and item['state']=='ROLLED_BACK':
                continue
            if not uncertain and abandoned is None:
                continue
            if (evidence['pending_journal_write'] or evidence.get('journal_status') or original is None
                    or item['state'] not in ('APPLYING','APPLIED','UNKNOWN')):
                raise ValueError('Interrupted project configuration requires inspecting the owned journal')
            following = abandoned if abandoned is not None else staged
            pin = lambda value: None if value is None else 'sha256:'+hashlib.sha256(value).hexdigest()
            if pin(original)!=item['before'] or pin(following)!=item['after']:
                raise ValueError('Interrupted project configuration no longer matches its journal')
            _plan(original,'status',None)
            pending.append((name, original, following))
        if not pending:
            return False
        if len(pending)!=1:
            raise ValueError('Multiple interrupted project operations need manual reconciliation')
        name, original, following = pending[0]
        plan = owner.plan(name,[Change('config.toml',original,following)],recovery=True)
        if owner.rollback(plan)['status']!='ROLLED_BACK':
            raise ValueError('Interrupted project configuration requires inspecting the owned journal')
        return True


def inspect_registration(root, *, expected=None):
    """Inspect the owned settings without requiring any installed wheel."""
    raw = _registration_bytes(root)
    status, _ = _plan(raw,'status',None)
    if status == 'ENABLED' and expected is not None:
        _plan(raw,'enable',expected)
    return dict(project=str(root), registration=status, client_observation='UNKNOWN')


def require_local_exclusions(root, *, memory=False, skill=False):
    if not any(os.path.lexists(parent/'.git') for parent in (root, *root.parents)):
        return
    directories = ['.codex/.arexon-operations/']
    if memory:
        directories.append('.arexon-session/')
    if skill:
        directories.append('/'.join(_SKILL_DIR)+'/')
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


_UNSPECIFIED_BYTES = object()


def configure(action, root, *, app=None, launcher=None, memory=False, expected=None, operation_id=None, binding=None,
              replace=None, expected_bytes=_UNSPECIFIED_BYTES):
    from arexon.workflows.operations import Change, OwnedChanges

    controls = root / '.codex'
    if expected_bytes is _UNSPECIFIED_BYTES:
        recover_interrupted_config_move(root)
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
        if expected_bytes is not _UNSPECIFIED_BYTES and current != expected_bytes:
            raise ValueError('Project configuration changed before the registry transaction')
        if expected is not None and _plan(current,'status',None)[0] == 'ENABLED':
            _plan(current,'enable',expected)
        if replace is not None:
            if _plan(current,'status',None)[0] != 'ENABLED':
                raise ValueError('The original owned registration is required for rebind')
            block = _BLOCK.search(current)
            _, body, _, has_policy = _owned_parts(current, _read_config(current), block)
            if has_policy and body == replace and body != desired:
                raise ValueError('Rebind would transfer a native approval to a different transport')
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


def rollback_dormant_activation(root, operation_id, before, desired):
    """Return to a dormant configuration using the original journal slot."""
    if _plan(before,'status',None)[0] != 'DISABLED':
        raise ValueError('Previous registration was not disabled')
    _, after = _plan(before,'enable',desired)
    return rollback_exact_registration(root,operation_id,before,after)


def rollback_exact_registration(root, operation_id, before, after):
    from arexon.workflows.operations import Change, OwnedChanges

    if not os.path.lexists(root/'.codex'):
        if before is None:
            return
        raise ValueError('Previous configuration directory is missing')
    with OwnedChanges(str(root/'.codex'),'arexon-codex-project',max_files=1,max_bytes=4*LIMIT) as owner:
        if owner._observe('config.toml') == before:
            return
        plan = owner.plan(operation_id,[Change('config.toml',before,after)],recovery=True)
        if owner.rollback(plan)['status'] != 'ROLLED_BACK':
            raise ValueError('Dormant rollback requires inspecting the owned operation evidence')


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
        project_services = ProjectServices(app, root, adapter)
        service = project_services.memory_tool()

        def cited_memory(args, ctx, callback=service.callback):
            require_local_exclusions(root,memory=True)
            normalized=dict(args,sources=support_paths(root,args['sources']))
            if 'fact_sources' in args:
                normalized['fact_sources']=support_paths(root,args['fact_sources'])
            started=time.perf_counter_ns()
            result=callback(normalized,ctx)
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
        read_factory=getattr(project_services,'memory_read_tool',None)
        if callable(read_factory):
            read_service=read_factory()
            def cited_read(args,ctx):
                return cited_memory(args,ctx,read_service.callback)
            tools.append(RegisteredTool(read_service.name,read_service.description,
                                        read_service.input_schema,cited_read,read_only=True))
    instructions = 'Follow native project instructions. '
    # Codex can show only a short first-line summary before the tools are discovered.
    if memory:
        memory_name='arexon_memory_read' if callable(read_factory) else 'arexon_memory'
        instructions += f'On resumption, {memory_name} can retrieve current cited decisions. '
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

        from dataclasses import replace
        tools = [replace(tool, callback=scoped(tool.callback)) for tool in tools]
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


_SKILL_DIR = ('.agents', 'skills', 'arexon-specialist-and-memory')
_SKILL = b"""---
name: arexon-specialist-and-memory
description: Find current project decisions or scoped guidance for complex work. Skip routine tasks and facts already available.
---

Follow project instructions. For an unresolved specialist need, request one arexon_support packet for known paths with automatic LIGHT, SMART or DEEP.

When a past decision matters, use optional arexon_memory_read. Cite checked CURRENT sources; consult the authoritative file for stale or missing results. Write memory only on request.

After denial or failure, continue natively with existing permissions. Wait at a pending approval. Report unavailable required guidance.
"""
_SKILL_MARK = b'\n<!-- AreXoN managed skill '


def sync_native_skill(root, enabled):
    """Reconcile the single optional entry point in a verified, opted-in project."""
    if os.name != 'posix':
        return 'UNAVAILABLE'
    relative = '/'.join(_SKILL_DIR) + '/'
    try:
        from arexon.workflows.operations import Change, OwnedChanges
        if not enabled and not os.path.lexists(root.joinpath(*_SKILL_DIR, 'SKILL.md')):
            return 'ABSENT'
        if any(os.path.lexists(parent/'.git') for parent in (root, *root.parents)):
            env = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
            env['GIT_OPTIONAL_LOCKS'] = '0'
            prefix = ['git','-C',str(root)]
            paths = [relative+'SKILL.md',relative+'.arexon-operations/']
            result = subprocess.run(prefix+['check-ignore','-z','--stdin'],input=os.fsencode('\0'.join(paths)+'\0'),
                                    capture_output=True,env=env,timeout=3)
            tracked = subprocess.run(prefix+['ls-files','-z','--',relative],
                                     capture_output=True,env=env,timeout=3)
            if (result.returncode or result.stdout != os.fsencode('\0'.join(paths)+'\0')
                    or tracked.returncode or tracked.stdout):
                return 'UNAVAILABLE'
        if not _skill_space(root):
            return 'UNAVAILABLE'
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        with OwnedChanges(str(root), 'arexon-skill-root') as project:
            identity = os.fstat(project._fd)
            stamp = ':'.join(str(x) for x in (identity.st_dev, identity.st_ino,
                                             getattr(identity, 'st_birthtime', None)))
            if identity.st_uid != os.getuid() or identity.st_mode & 0o022:
                return 'UNAVAILABLE'
            ownership = hashlib.sha256(stamp.encode()).hexdigest().encode()
            desired = _SKILL + _SKILL_MARK + ownership + b' -->\n'
            fd = os.dup(project._fd)
            try:
                for part in _SKILL_DIR:
                    try:
                        child = os.open(part,flags,dir_fd=fd)
                    except FileNotFoundError:
                        if not enabled:
                            return 'ABSENT'
                        os.mkdir(part,0o700,dir_fd=fd)
                        child = os.open(part,flags,dir_fd=fd)
                    os.close(fd)
                    fd = child
                    info = os.fstat(fd)
                    if info.st_uid != os.getuid() or info.st_mode & 0o022:
                        return 'UNAVAILABLE'
                project._current()
                directory = root.joinpath(*_SKILL_DIR)
                with OwnedChanges(str(directory), 'arexon-native-skill',max_files=1,max_bytes=8192) as owner:
                    if not os.path.samestat(os.fstat(fd),os.fstat(owner._fd)) or not _skill_space(directory):
                        return 'UNAVAILABLE'
                    current = owner._observe('SKILL.md')
                    if current is not None and current != desired:
                        return 'PRESERVED'
                    if (current is not None) == enabled:
                        return 'PRESENT' if enabled else 'ABSENT'
                    new = desired if enabled else None
                    outcome = owner.apply(owner.plan('skill-'+uuid4().hex,[Change('SKILL.md',current,new)]))
                    if outcome['status'] != 'APPLIED':
                        return 'UNAVAILABLE'
                    return 'INSTALLED' if enabled else 'REMOVED'
            finally:
                os.close(fd)
    except (OSError,ValueError,TypeError,ImportError,subprocess.SubprocessError):
        return 'UNAVAILABLE'


def _skill_space(root):
    v = os.statvfs(root)
    return v.f_bavail*v.f_frsize - 1024*1024 >= 30*1024**3
