"""On-demand private rollup of explicitly selected native Codex logs."""

import argparse
from collections import defaultdict
from datetime import date, datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import sys


_FIELDS = ('total_tokens', 'uncached_input_tokens', 'cached_input_tokens', 'output_tokens',
           'wall_ms', 'tool_calls', 'arexon_mcp_calls', 'agents', 'review_requests', 'memory_calls')
_LABELS = ('Total tokens', 'Uncached input', 'Cached input', 'Output tokens', 'Recorded span (ms)',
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
            result = observer._observe_descriptor(descriptor, thread, reserve=reserve)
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
                                models=result['model_history'] or None,
                                reasoning=result['effort_history'] or None,
                                skills=operations.get('arexon_selected_skills',context.get('skills')), total_tokens=tokens.get('total_tokens'),
                                uncached_input_tokens=(tokens['input_tokens']-tokens['cached_input_tokens']) if tokens else None,
                                cached_input_tokens=tokens.get('cached_input_tokens'), output_tokens=tokens.get('output_tokens'),
                                wall_ms=None if span is None else span//1_000_000,
                                tool_calls=operations.get('tool_calls'),arexon_mcp_calls=operations.get('arexon_mcp_calls'),
                                agents=(len(result['observed_child_ids']) or None) if current else None,
                                review_requests=operations.get('review_requests'), memory_calls=operations.get('memory_calls'))
    rows = sorted(sessions.values(), key=lambda row: (row['day'],row['project'],row['session']))
    return dict(sessions=rows, failures=failures, unknown_roles=sum(row['role']=='UNKNOWN' for row in rows), projects=rollup(rows, 'project'), periods=rollup(rows, 'day'),
                bytes_read_budget_used=_MAX_BYTES-budget,
                scope='Native local logs, totals by UTC session start, root sessions only in rollups')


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

    excluded = f"{report['unknown_roles']} sessions with unknown roles and {len(report['failures'])} unreadable logs are excluded from project and day totals."
    session_headers = ('Project','Session','UTC start','Role','Status','Models','Reasoning','Skills',*_LABELS)
    session_fields = ('project','session','day','role','status','models','reasoning','skills',*_FIELDS)
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>AreXoN Performance Monitor</title><style>
    body{margin:2rem auto;padding:0 1rem;max-width:85rem;background:#f5f4ee;color:#192d24;font:16px/1.5 system-ui,sans-serif}h1{font-size:clamp(2rem,4vw,3rem);letter-spacing:-.04em}div{overflow:auto}table{border-collapse:collapse;width:100%;margin-bottom:1.75rem;background:#fffdf6}td,th{text-align:left;vertical-align:top;padding:.45rem .7rem;border-bottom:1px solid #d5ded5}th{background:#e2ede3}p{max-width:80ch}</style>
    <h1>AreXoN Performance Monitor</h1><p>Native Codex session counters. Cache and reasoning are token subsets. Sessions are grouped by their UTC start date. Recorded spans can include idle time. Model tool calls and observed AreXoN child tool calls are separate counters. Child sessions are visible separately to avoid overlap in totals.</p>''' + (
        '<p>'+escape(excluded)+'</p><h2>Projects</h2>'+summary('projects')+'<h2>UTC days</h2>'+summary('periods')
        +'<h2>Sessions</h2>'+table(session_headers, ([row[field] for field in session_fields] for row in report['sessions']))
        +'<h2>Unreadable or unqualified logs</h2>'+table(('Session','Status'), ((row['session'],row['status']) for row in report['failures'])))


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
    args = parser.parse_args(argv)
    try:
        report = inspect_logs(args.session_log, log_root=args.log_root, observer=observer,
                              since=args.since, until=args.until)
        if args.html:
            descriptor = os.open(args.html, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor,'w',encoding='utf-8') as output:
                output.write(render(report))
        else:
            print(json.dumps(report,indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    return 2 if report['failures'] else 0


if __name__ == '__main__':
    sys.exit(main())
