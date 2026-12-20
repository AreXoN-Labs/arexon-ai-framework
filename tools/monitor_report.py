"""On-demand private rollup of explicitly selected native Codex logs."""

import argparse
import csv
from collections import defaultdict
from datetime import date, datetime, timezone
from html import escape
import tempfile
import json
import os
from pathlib import Path
import re
import sys


_FIELDS = ('total_tokens', 'uncached_input_tokens', 'cached_input_tokens', 'output_tokens',
           'wall_ms', 'task_wall_ms', 'tasks', 'tool_calls', 'arexon_mcp_calls', 'agents', 'review_requests', 'memory_calls')
_LABELS = ('Total tokens', 'Uncached input', 'Cached input', 'Output tokens', 'Recorded span (ms)', 'Completed-task time (ms)', 'Completed tasks',
           'Model tool calls', 'Observed AreXoN MCP calls', 'Observed agents', 'Review requests', 'Memory calls')
_ROLLOUT = re.compile(r'rollout-.*-([0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12})\.jsonl')
_MAX_LOGS = 100
_MAX_BYTES = 64 * 1024 * 1024


def inspect_logs(paths, *, log_root, observer, since=None, until=None):
    if not 1 <= len(paths) <= _MAX_LOGS:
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
        try:
            descriptor = observer._open_beneath(root, relative)
            result = observer._observe_descriptor(descriptor, thread, reserve=reserve, metrics_only=True)
        except (OSError, ValueError, UnicodeError, KeyError) as error:
            failures.append(dict(session=thread, status=type(error).__name__))
            continue
        session = result.get('session_identity') or {}
        identity = session.get('cwd')
        started = result.get('first_record_epoch_us')
        if not identity or started is None:
            failures.append(dict(session=thread, status='UNKNOWN_SESSION_IDENTITY'))
            continue
        day = datetime.fromtimestamp(started/1_000_000,timezone.utc).date()
        if (since and day < since) or (until and day > until):
            continue
        current = result['status']=='OBSERVED' and result['complete_snapshot'] and result['completed_event_observed']
        tokens = result.get('usage') if current else None
        tokens = tokens or {}
        operations = result['observed_operations'] if current else {}
        context = result.get('context') or {}
        span = result.get('session_record_wall_ns') if current else None
        sessions[thread] = dict(session=thread, project=identity, day=day.isoformat(),
                                role=result['session_role'] or 'UNKNOWN',
                                status='OBSERVED' if current else 'PARTIAL',
                                kind=result.get('session_kind'),
                                last_activity=datetime.fromtimestamp(result['last_record_epoch_us']/1_000_000,timezone.utc).isoformat(timespec='seconds') if result.get('last_record_epoch_us') is not None else None,
                                models=result['model_history'] or None,
                                reasoning=result['effort_history'] or None,
                                skills=operations.get('arexon_selected_skills',context.get('skills')), total_tokens=tokens.get('total_tokens'),
                                uncached_input_tokens=(tokens['input_tokens']-tokens['cached_input_tokens']) if tokens else None,
                                cached_input_tokens=tokens.get('cached_input_tokens'), output_tokens=tokens.get('output_tokens'),
                                wall_ms=None if span is None else span//1_000_000,
                                tasks=result.get('completed_tasks') if current else None,
                                task_wall_ms=result.get('completed_task_wall_ms') if current else None,
                                tool_calls=operations.get('tool_calls'),arexon_mcp_calls=operations.get('arexon_mcp_calls'),
                                agents=(len(result['observed_child_ids']) or None) if current else None,
                                review_requests=operations.get('review_requests'), memory_calls=operations.get('memory_calls'))
    rows = sorted(sessions.values(), key=lambda row: (row['day'],row['project'],row['session']))
    return dict(sessions=rows, failures=failures, unknown_roles=sum(row['role']=='UNKNOWN' for row in rows), projects=rollup(rows, 'project'), periods=rollup(rows, 'day'),
                bytes_read_budget_used=_MAX_BYTES-budget,
                capture=dict(since=since.isoformat() if since else None, until=until.isoformat() if until else None,
                             generated_utc=datetime.now(timezone.utc).isoformat(timespec='seconds')),
                scope='Native local logs, totals by UTC session start, root sessions only in rollups')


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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--log-root', type=Path, default=Path.home()/'.codex/sessions')
    parser.add_argument('--session-log', type=Path, action='append', required=True)
    parser.add_argument('--since', type=date.fromisoformat)
    parser.add_argument('--until', type=date.fromisoformat)
    parser.add_argument('--html', type=Path)
    parser.add_argument('--refresh', action='store_true', help='Atomically refresh an existing private dashboard')
    args = parser.parse_args(argv)
    if args.refresh and args.html is None:
        parser.error('--refresh requires --html')
    try:
        report = inspect_logs(args.session_log, log_root=args.log_root, observer=observer,
                              since=args.since, until=args.until)
        if args.html:
            write_html(args.html, report, refresh=args.refresh)
        else:
            print(json.dumps(report,indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    return 2 if report['failures'] else 0


if __name__ == '__main__':
    sys.exit(main())
