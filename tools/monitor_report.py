"""On-demand private rollup of explicitly selected native Codex logs."""

import argparse
import csv
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from html import escape
import tempfile
import json
import os
from pathlib import Path
import re
import stat
import sys


_FIELDS = ('total_tokens', 'uncached_input_tokens', 'cached_input_tokens', 'output_tokens',
           'wall_ms', 'task_wall_ms', 'tasks', 'tool_calls', 'arexon_mcp_calls', 'agents', 'review_requests', 'memory_calls')
_LABELS = ('Total tokens', 'Uncached input', 'Cached input', 'Output tokens', 'Recorded span (ms)', 'Completed-task time (ms)', 'Completed tasks',
           'Model tool calls', 'Observed AreXoN MCP calls', 'Observed agents', 'Review requests', 'Memory calls')
_ROLLOUT = re.compile(r'rollout-.*-([0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12})\.jsonl')
_MAX_LOGS = 100
_MAX_BYTES = 64 * 1024 * 1024
_MAX_HEADERS = 4096
_MAX_HEADER_BYTES = 2 * 1024 * 1024
_MAX_DISCOVERY_BYTES = 16 * 1024 * 1024
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def inspect_logs(paths, *, log_root, observer, since=None, until=None, project_bindings=None):
    if len(paths) > _MAX_LOGS or not paths and project_bindings is None:
        raise ValueError(f'Select 1–{_MAX_LOGS} session logs')
    if since and until and since > until:
        raise ValueError('Start date must not follow end date')
    root = Path(log_root).absolute()
    budget = _MAX_BYTES
    sessions = {}
    seen = set()
    failures = []

    def reserve(size):
        nonlocal budget
        if size > budget:
            raise ValueError('Batch byte limit exceeded')
        budget -= size

    for path in paths:
        path = Path(path)
        match = _ROLLOUT.fullmatch(path.name)
        if match is None:
            raise ValueError('Expected native rollout filename with session ID')
        thread = match[1]
        if thread in seen:
            raise ValueError('Duplicate session ID in input')
        seen.add(thread)
        relative = path.relative_to(root) if path.is_absolute() else path
        binding = None if project_bindings is None else project_bindings[thread]
        def admit_header(row):
            nonlocal start_day
            _, cwd, start_day, _ = _project_header(row, thread)
            if binding is not None and (cwd, start_day) != binding[1:]:
                raise ValueError('Registered session changed before observation')

        start_day = None
        try:
            descriptor = observer._open_beneath(root, relative)
            result = observer._observe_descriptor(descriptor, thread, reserve=reserve, metrics_only=True,
                                                  admit_header=admit_header)
            last_us = result.get('last_record_epoch_us')
            success_us = result['observed_operations'].get('last_arexon_success_epoch_us')
            last_arexon_use = None if success_us is None else (
                _EPOCH + timedelta(microseconds=success_us)).isoformat(timespec='microseconds')
            last_activity = None if last_us is None else (
                _EPOCH + timedelta(microseconds=last_us)).isoformat(timespec='seconds')
        except (OSError, ValueError, KeyError, OverflowError) as error:
            failures.append(dict(session=thread, status=type(error).__name__))
            continue
        session = result.get('session_identity') or {}
        identity = session.get('cwd')
        if not identity or start_day is None:
            failures.append(dict(session=thread, status='UNKNOWN_SESSION_IDENTITY'))
            continue
        day = start_day
        if (since and day < since) or (until and day > until):
            continue
        current = result['status']=='OBSERVED' and result['complete_snapshot'] and result['completed_event_observed']
        tokens = result.get('usage') if current else None
        tokens = tokens or {}
        observed = result['observed_operations']
        operations = observed if current else {}
        use = observed.get('arexon_use', 'UNKNOWN')
        if not current and use != 'SUCCESS_OBSERVED':
            use = 'UNKNOWN' if use in ('NO_CALL_OBSERVED', 'UNKNOWN') else 'OUTCOME_UNKNOWN'
        context = result.get('context') or {}
        span = result.get('session_record_wall_ns') if current else None
        sessions[thread] = dict(session=thread, project=identity if binding is None else binding[0], day=day.isoformat(),
                                role=result['session_role'] or 'UNKNOWN',
                                status='OBSERVED' if current else 'PARTIAL',
                                kind=result.get('session_kind'),
                                last_activity=last_activity,last_arexon_use=last_arexon_use,
                                models=result['model_history'] or None,
                                reasoning=result['effort_history'] or None,
                                skills=operations.get('arexon_selected_skills',context.get('skills')), total_tokens=tokens.get('total_tokens'),
                                uncached_input_tokens=(tokens['input_tokens']-tokens['cached_input_tokens']) if tokens else None,
                                cached_input_tokens=tokens.get('cached_input_tokens'), output_tokens=tokens.get('output_tokens'),
                                wall_ms=None if span is None else span//1_000_000,
                                tasks=result.get('completed_tasks') if current else None,
                                task_wall_ms=result.get('completed_task_wall_ms') if current else None,
                                tool_calls=operations.get('tool_calls'),arexon_mcp_calls=operations.get('arexon_mcp_calls'),
                                arexon_use=use,
                                agents=(len(result['observed_child_ids']) or None) if current else None,
                                review_requests=operations.get('review_requests'), memory_calls=operations.get('memory_calls'))
    rows = sorted(sessions.values(), key=lambda row: (row['day'],row['project'],row['session']))
    return dict(sessions=rows, failures=failures, unknown_roles=sum(row['role']=='UNKNOWN' for row in rows), projects=rollup(rows, 'project'), periods=rollup(rows, 'day'),
                arexon_usage=rollup(rows, 'arexon_use'),
                arexon_usage_scope=('Descriptive grouping by observed arexon_lite MCP evidence in root-session logs. '
                                    'No observed call leaves historical availability unknown. Session totals include all work.'),
                bytes_read_budget_used=_MAX_BYTES-budget,
                capture=dict(since=since.isoformat() if since else None, until=until.isoformat() if until else None,
                             generated_utc=datetime.now(timezone.utc).isoformat(timespec='seconds')),
                scope='Native local logs, totals by UTC session start, root sessions only in rollups')


def _project_header(row, expected_thread):
    payload = row.get('payload') if type(row) is dict and row.get('type') == 'session_meta' else None
    if type(payload) is not dict or payload.get('id') != expected_thread:
        raise ValueError('Unconfirmed session header')
    cwd, timestamp = payload.get('cwd'), row.get('timestamp')
    if (type(cwd) is not str or not Path(cwd).is_absolute() or '..' in Path(cwd).parts
            or '\0' in cwd or type(timestamp) is not str or not 1 <= len(timestamp) <= 64):
        raise ValueError('Invalid native session scope')
    started = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
    if started.tzinfo is None:
        raise ValueError('Native session time requires a timezone')
    source = payload.get('source')
    auxiliary = (payload.get('thread_source') in ('guardian_review', 'subagent')
                 or isinstance(payload.get('parent_thread_id'), str)
                 or isinstance(source, dict) and 'subagent' in source)
    return started, cwd, started.astimezone(timezone.utc).date(), auxiliary


def _session_paths(root, since, until):
    if since is None or until is None or (until - since).days > 31:
        yield from root.glob('[0-9][0-9][0-9][0-9]/[0-9][0-9]/[0-9][0-9]/rollout-*.jsonl')
        return
    # Folder dates are in local time. Preserve the adjacent UTC-boundary days
    # while avoiding directory scans outside a bounded report window.
    start = max(date.min.toordinal(), since.toordinal() - 1)
    stop = min(date.max.toordinal(), until.toordinal() + 1)
    for ordinal in range(start, stop + 1):
        day = date.fromordinal(ordinal)
        folder = root / f'{day.year:04d}' / f'{day.month:02d}' / f'{day.day:02d}'
        yield from folder.glob('rollout-*.jsonl')


def inspect_registered_logs(project_roots, *, log_root, observer, since=None, until=None, project_id=None, headers_only=False):
    """Discover canonical native headers for all registered roots independently of activation."""
    if type(project_roots) is not dict or not 1 <= len(project_roots) <= 256:
        raise ValueError('Supply 1–256 registered project roots')
    roots = {}
    for key, path in project_roots.items():
        if type(key) is not str or re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',key) is None or not isinstance(path,(str,Path)):
            raise ValueError('Invalid registered project entry')
        path = Path(path)
        if (not path.is_absolute() or len(path.parts) < 2 or '..' in path.parts
                or '\0' in str(path) or path in roots):
            raise ValueError('Invalid or duplicate project identity')
        roots[path] = key
    if project_id is not None and project_id not in project_roots:
        raise ValueError('Unknown registered project')
    if since and until and since > until:
        raise ValueError('Start date must not follow end date')
    matched = {key: set() for key in project_roots if project_id is None or key == project_id}
    root = Path(log_root).absolute()
    if not root.is_dir():
        raise ValueError('Native log directory is unavailable')
    candidates, seen_ids, duplicate_ids = {}, set(), set()
    headers = header_bytes = unknown_headers = 0
    truncated = False
    for path in _session_paths(root, since, until):
        relative = path.relative_to(root)
        try:
            folder_day = date(*map(int, relative.parts[:3]))
        except ValueError:
            continue
        # The filename directories use local dates; the report uses UTC.
        if (since and (since-folder_day).days>1) or (until and (folder_day-until).days>1):
            continue
        parsed = _ROLLOUT.fullmatch(path.name)
        if parsed is None:
            continue
        if headers == _MAX_HEADERS or header_bytes == _MAX_DISCOVERY_BYTES:
            truncated = True
            break
        headers += 1
        thread = parsed[1]
        try:
            fd=observer._open_beneath(root,relative)
            info=None
            try:
                info=os.fstat(fd)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError('Untrusted session file')
                available=min(info.st_size,_MAX_HEADER_BYTES,_MAX_DISCOVERY_BYTES-header_bytes)
                raw=observer.read_native_header(fd,available)
            finally:
                try:
                    if info is not None and stat.S_ISREG(info.st_mode):
                        header_bytes+=os.lseek(fd,0,os.SEEK_CUR)
                finally:
                    os.close(fd)
            started, cwd, day, auxiliary = _project_header(observer.strict(raw), thread)
        except (OSError, ValueError, KeyError, OverflowError):
            unknown_headers += 1
            continue
        if (since and day < since) or (until and day > until):
            continue
        if thread in seen_ids:
            duplicate_ids.add(thread)
        seen_ids.add(thread)
        location = Path(cwd)
        project = next((p for p in (location, *location.parents) if p in roots), None)
        if project is None:
            continue
        key = roots[project]
        if key in matched:
            matched[key].add(thread)
        candidates.setdefault(thread, (key, path, (str(project), cwd, day), started, auxiliary))

    selected = [(thread, item) for thread, item in candidates.items() if thread not in duplicate_ids and item[0] in matched]
    selected.sort(key=lambda pair: (not pair[1][4], pair[1][3], pair[0]), reverse=True)
    chosen = [] if headers_only else selected[:_MAX_LOGS]
    report = inspect_logs([item[1] for _,item in chosen], log_root=root, observer=observer,
                          since=since, until=until, project_bindings={thread:item[2] for thread,item in chosen})
    failures = report['failures']
    failures.extend(dict(session=thread, status='DUPLICATE_SESSION_ID') for thread in sorted(duplicate_ids)
                    if any(thread in threads for threads in matched.values()))
    if not headers_only:
        failures.extend(dict(session=thread, status='RECENT_SESSIONS_LIMIT') for thread,_ in selected[_MAX_LOGS:])
    reported = defaultdict(int)
    uncertain_roles = set()
    for row in report['sessions']:
        key=roots[Path(row['project'])]
        reported[key] += 1
        if row['role']=='UNKNOWN':
            uncertain_roles.add(key)
    counts={key:dict(matched=len(ids),reported=reported[key]) for key,ids in matched.items()}
    partial_rows=sum(row['status']=='PARTIAL' for row in report['sessions'])
    inventory_complete=not (headers_only or truncated or unknown_headers)
    covered={str(root) for root,key in roots.items() if inventory_complete and key in counts
             and counts[key]['matched']==counts[key]['reported'] and key not in uncertain_roles}
    report['scanned_projects']=sorted(covered)
    report['project_profiles']=[dict(id=key,project=str(root)) for root,key in roots.items() if key in matched]
    metrics_incomplete=not headers_only and (len(covered)!=len(matched) or partial_rows)
    report['coverage']=dict(status='PARTIAL' if truncated or unknown_headers or failures or metrics_incomplete else 'OBSERVED',
                            headers_only=headers_only,headers=headers,header_bytes=header_bytes,
                            unknown_headers=unknown_headers,discovery_limit_reached=truncated,
                            partial_rows=partial_rows,unknown_roles=report['unknown_roles'],projects=counts)
    for group in report['projects']:
        if group['group'] not in covered:
            for metric in group['metrics'].values():metric['value']=None
    if len(covered)!=len(matched):
        for group in report['periods']:
            for metric in group['metrics'].values():metric['value']=None
    return report


def framework_capabilities(path):
    """Project the documented release scope without deriving percentage scores."""
    groups = {'SM01_CORE': [], 'OPTIONAL_LOCAL': []}
    with Path(path).open(encoding='utf-8',newline='') as stream:
        reader = csv.DictReader(stream)
        columns = ('capability_id','name','status','qualification_status','platform_macos_status')
        required = set(columns) | {'alpha_scope'}
        if not required <= set(reader.fieldnames or ()):
            raise ValueError('Missing capability status columns')
        seen = set()
        for row in reader:
            if len(seen)>=256 or row['capability_id'] in seen:
                raise ValueError('Duplicate or oversized capability register')
            seen.add(row['capability_id'])
            if row['alpha_scope'] in groups:
                if any(not row[key] or len(row[key])>250 for key in columns):
                    raise ValueError('Invalid capability status value')
                groups[row['alpha_scope']].append({key:row[key] for key in columns})
    return groups


def rollup(sessions, by):
    groups = defaultdict(list)
    for row in sessions:
        if row['role']=='root':
            groups[row[by]].append(row)
    result = []
    for key, rows in sorted(groups.items()):
        totals = {}
        for field in _FIELDS:
            values = [row[field] for row in rows if row[field] is not None]
            totals[field] = dict(value=sum(values) if len(values)==len(rows) else None,
                                 observed=len(values), sessions=len(rows))
        result.append(dict(group=key, sessions=len(rows), metrics=totals))
    return result


def render(report):
    def cell(value):
        if value is None:
            return 'UNKNOWN'
        if isinstance(value,list):
            return escape(', '.join(value))
        return escape(str(value))

    def table(headers, rows):
        return ('<div><table><thead><tr>'+''.join(f'<th scope="col">{cell(v)}</th>' for v in headers)
                +'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{cell(v)}</td>' for v in row)+'</tr>' for row in rows)
                +'</tbody></table></div>')

    def summary(section):
        return table(('Group','Sessions',*_LABELS), ((row['group'], row['sessions'], *(
            f"UNKNOWN ({entry['observed']}/{entry['sessions']} observed)" if entry['value'] is None else entry['value']
            for entry in row['metrics'].values())) for row in report[section]))

    session_headers = ('Project','Session','UTC start','Role','Status','Models','Reasoning','Skills',*_LABELS)
    session_fields = ('project','session','day','role','status','models','reasoning','skills',*_FIELDS)
    fallback = ('<p>Enable JavaScript for date filters and charts. The complete snapshot is below.</p>'
                + '<h2>Projects</h2>'+summary('projects')+'<h2>Sessions</h2>'
                + table(session_headers, ([row[field] for field in session_fields] for row in report['sessions'])))
    # JSON inside an HTML script element must not let log fields terminate the element.
    payload = json.dumps(report, ensure_ascii=True).replace('<', r'\u003c')
    template = Path(__file__).with_name('monitor_dashboard.html').read_text(encoding='utf-8')
    return template.replace('/*DATA*/',payload,1).replace('<!--NOSCRIPT-->',fallback,1)


def write_html(path, report, *, refresh=False):
    data = render(report).encode()
    if not refresh:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, 'wb') as output:
            output.write(data)
        return
    import stat
    try:
        info = path.lstat()
    except FileNotFoundError:
        info = None
    if info is not None:
        if not (stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and not info.st_mode & 0o077):
            raise ValueError('Refresh only a private, regular owner file')
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, 'rb') as current:
            if not os.path.samestat(info, os.fstat(current.fileno())) or current.readline(80) != data.splitlines(keepends=True)[0]:
                raise ValueError('Refresh only an existing private AreXoN dashboard')
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.arexon-monitor-', delete=False) as output:
        staged = Path(output.name)
        try:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
            if info is None:
                os.link(staged, path, follow_symlinks=False)
            else:
                # The destination directory is operator-owned. Refuse an observed
                # change to the original before replacing the dashboard.
                fresh = path.lstat()
                if not os.path.samestat(info, fresh) or (info.st_mtime_ns, info.st_size) != (fresh.st_mtime_ns, fresh.st_size):
                    raise ValueError('The dashboard changed during refresh')
                os.replace(staged, path)
        finally:
            staged.unlink(missing_ok=True)


def main(argv=None):
    # The launcher loads this sibling by exact path when running Python -I -S.
    import importlib.util
    spec = importlib.util.spec_from_file_location('passive_session_monitor', Path(__file__).with_name('session_monitor.py'))
    observer = importlib.util.module_from_spec(spec); spec.loader.exec_module(observer)
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--log-root', type=Path, default=Path.home()/'.codex/sessions')
    inputs=parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--session-log', type=Path, action='append')
    inputs.add_argument('--project-roots', type=Path, help='Private JSON object mapping project IDs to absolute roots')
    parser.add_argument('--project-profiles', type=Path, help='Optional private registered-project labels and status')
    parser.add_argument('--project', help='Registered project ID to report')
    parser.add_argument('--headers-only', action='store_true', help='Inventory registered session headers without reading metrics')
    parser.add_argument('--since', type=date.fromisoformat)
    parser.add_argument('--until', type=date.fromisoformat)
    parser.add_argument('--html', type=Path)
    parser.add_argument('--refresh', action='store_true', help='Atomically refresh an existing private dashboard')
    args = parser.parse_args(argv)
    if args.refresh and args.html is None:
        parser.error('--refresh requires --html')
    if (args.project is not None or args.headers_only or args.project_profiles is not None) and args.project_roots is None:
        parser.error('Project selectors and profiles require --project-roots')
    if args.headers_only and args.html:
        parser.error('--headers-only produces a JSON inventory')
    try:
        if args.project_roots is None:
            report=inspect_logs(args.session_log, log_root=args.log_root, observer=observer,
                                since=args.since, until=args.until)
        else:
            descriptor=os.open(args.project_roots,os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(descriptor,'rb') as stream:
                info=os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_size>1024*1024:
                    raise ValueError('Expected a bounded project roots file')
                roots=observer.strict(stream.read(1024*1024+1))
            report=inspect_registered_logs(roots, log_root=args.log_root, observer=observer,
                                           since=args.since, until=args.until, project_id=args.project,
                                           headers_only=args.headers_only)
            if args.project_profiles is not None:
                descriptor=os.open(args.project_profiles,os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                with os.fdopen(descriptor,'rb') as stream:
                    info=os.fstat(stream.fileno())
                    if not stat.S_ISREG(info.st_mode) or info.st_size>1024*1024:
                        raise ValueError('Expected a bounded project profiles file')
                    profiles=observer.strict(stream.read(1024*1024+1))
                allowed=set(roots.values()) if args.project is None else {roots[args.project]}
                if (type(profiles) is not list or any(type(row) is not dict
                        or set(row) != {'project','name','availability','version'}
                        or any(not isinstance(value,str) or not value.isprintable() for value in row.values())
                        or row['project'] not in roots.values() for row in profiles)):
                    raise ValueError('Project profiles must match the private registered roots')
                report['project_profiles']=[row for row in profiles if row['project'] in allowed]
        if args.html:
            write_html(args.html, report, refresh=args.refresh)
        else:
            print(json.dumps(report,indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    return 2 if report['failures'] or report.get('coverage', {}).get('status')=='PARTIAL' else 0


if __name__ == '__main__':
    sys.exit(main())
