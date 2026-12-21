"""On-demand private rollup of explicitly selected native Codex logs."""

import argparse
import csv
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from html import escape
import hashlib
import shutil
import time
import tempfile
import json
import os
from pathlib import Path
import re
import stat
import sys


_FIELDS = ('total_tokens', 'uncached_input_tokens', 'cached_input_tokens', 'output_tokens',
           'wall_ms', 'task_wall_ms', 'tasks', 'tool_calls', 'arexon_mcp_calls', 'agents', 'review_requests', 'memory_calls',
           'input_tokens', 'reasoning_output_tokens', 'mcp_wall_ms', 'framework_handler_ms',
           'context_preparation_ms', 'support_text_bytes', 'model_wall_ms','native_mcp_completions','native_mcp_wall_ms',
           'arexon_mcp_requests','arexon_mcp_started','arexon_mcp_succeeded','arexon_mcp_failed','arexon_mcp_unresolved','memory_repeat_reads')
_LABELS = ('Total tokens', 'Uncached input', 'Cached input', 'Output tokens', 'Recorded span (ms)', 'Completed-task time (ms)', 'Completed tasks',
           'Model tool calls', 'Observed AreXoN MCP calls', 'Observed agents', 'Review requests', 'Memory calls',
           'Input tokens', 'Reasoning output tokens', 'AreXoN MCP wall time', 'Framework handler time',
           'Context preparation time', 'Support response text bytes', 'Model-only time','Native MCP completions','Native MCP wall time',
           'AreXoN MCP requests','AreXoN MCP starts','Successful AreXoN calls','Failed AreXoN calls','Unresolved AreXoN outcomes','Repeated exact scoped memory recalls')
_ROLLOUT = re.compile(r'rollout-.*-([0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12})\.jsonl')
_MAX_LOGS = 100
_MAX_BYTES = 64 * 1024 * 1024
_MAX_HEADERS = 4096
_MAX_HEADER_BYTES = 2 * 1024 * 1024
_MAX_DISCOVERY_BYTES = 16 * 1024 * 1024
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


_CACHE_VERSION = 3
_MONITOR_VERSION = 'PI07'
_CACHE_LIMIT = 8 * 1024 * 1024
_CACHE_ENTRIES = _MAX_HEADERS + _MAX_LOGS
_STORAGE_RESERVE = 30 * 1024**3

_METRIC_SOURCE = dict.fromkeys(_FIELDS, 'observed') | dict.fromkeys(
    ('uncached_input_tokens','wall_ms','task_wall_ms','tasks','tool_calls','arexon_mcp_calls','agents',
     'review_requests','memory_calls','mcp_wall_ms','framework_handler_ms','context_preparation_ms',
     'support_text_bytes','native_mcp_completions','native_mcp_wall_ms','arexon_mcp_requests','arexon_mcp_started',
     'arexon_mcp_succeeded','arexon_mcp_failed','arexon_mcp_unresolved','memory_repeat_reads'), 'derived') | {'model_wall_ms':'unavailable'}

_MISSING = {
    'incomplete_snapshot':'The captured session has no verified terminal boundary or a complete record.',
    'no_input_tokens':'No input tokens were recorded for the measured sessions.',
    'no_usage':'No native token counter was recorded.',
    'no_model':'No model identifier was recorded in turn settings.',
    'no_reasoning':'No reasoning effort was recorded in turn settings.',
    'no_timestamp':'No usable native timestamp was recorded.',
    'no_tasks':'No complete, uniquely identified task record was captured.',
    'no_task_time':'At least one task has missing or conflicting duration evidence.',
    'no_operation':'No matching operation was recorded; this event stream cannot certify zero.',
    'no_mcp':'No qualifying AreXoN MCP completion was captured.',
    'no_support':'No qualifying AreXoN support response was captured.',
    'no_mcp_time':'A native MCP completion is missing a duration or has conflicting evidence.',
    'no_handler_time':'The tool result did not retain the AreXoN handler measurement.',
    'no_preparation_time':'The support result did not retain a context preparation measurement.',
    'no_text_size':'Support response text was absent, conflicting or was not entirely text.',
    'no_packet_metadata':'The recorded response did not identify selected skills or resources.',
    'no_model_time':'The local stream has no model-only timing. Task time and first-token latency include other work.',
    'no_first_token':'The native task record has no first-token latency.',
    'no_profile_metadata':'Current profile metadata was not supplied to this report.',
    'no_install_metadata':'Installed runtime metadata was not supplied to this report.',
    'no_release_listing':'No cached public listing matches the installed build.',
    'no_role':'The native header did not identify a main or auxiliary session.',
    'no_origin':'The native header did not identify the client. It cannot certify the launcher or resume entry point.',
}

_TOKEN_FIELDS = ('total_tokens','input_tokens','uncached_input_tokens','cached_input_tokens','output_tokens',
                 'reasoning_output_tokens')


def _metric_gaps(row, current):
    reasons = dict.fromkeys(_TOKEN_FIELDS, 'no_usage')
    reasons.update(wall_ms='no_timestamp', task_wall_ms='no_task_time', tasks='no_tasks',
                   models='no_model', reasoning='no_reasoning', skills='no_packet_metadata',
                   mcp_wall_ms='no_mcp_time', framework_handler_ms='no_handler_time',
                   context_preparation_ms='no_preparation_time', support_text_bytes='no_text_size',
                   model_wall_ms='no_model_time', origin='no_origin', native_mcp_completions='no_operation',
                   native_mcp_wall_ms='no_mcp_time')
    reasons.update(dict.fromkeys(('tool_calls','arexon_mcp_calls','agents','review_requests','memory_calls',
                                  'arexon_mcp_requests','arexon_mcp_started','arexon_mcp_succeeded','arexon_mcp_failed','arexon_mcp_unresolved','memory_repeat_reads'),
                                'no_operation'))
    if row['arexon_use'] in ('UNKNOWN','NO_CALL_OBSERVED'):
        reasons.update(dict.fromkeys(('mcp_wall_ms','framework_handler_ms'), 'no_mcp'))
        reasons.update(dict.fromkeys(('context_preparation_ms','support_text_bytes'), 'no_support'))
    if not current:
        reasons.update(dict.fromkeys((*_TOKEN_FIELDS,'wall_ms','task_wall_ms','tasks','tool_calls',
                                     'arexon_mcp_calls','agents','review_requests','memory_calls',
                                     'mcp_wall_ms','framework_handler_ms','context_preparation_ms',
                                     'support_text_bytes','native_mcp_completions','native_mcp_wall_ms'), 'incomplete_snapshot'))
    if row['role']=='UNKNOWN':
        reasons['role']='no_role'
    return {key:reason for key,reason in reasons.items() if row[key] is None or key=='role'}


def _metric_sum(rows, field):
    values=[row[field] for row in rows if row[field] is not None]
    return sum(values) if values and len(values)==len(rows) else None


def _descriptor_key(fd, root, relative, label):
    info=os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1:
        raise ValueError('Untrusted session file')
    identity=(str(root),str(relative),label,info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns)
    return hashlib.sha256(repr(identity).encode()).hexdigest()


_ROW_STRINGS = frozenset(('session','project','day','role','status','kind','last_activity','last_arexon_use','origin','arexon_use'))
_ROW_LISTS = frozenset(('models','reasoning','skills'))
_TASK_NUMBERS = frozenset(('task_wall_ms','first_token_ms'))
_MCP_NUMBERS = frozenset(('mcp_wall_ms','text_bytes','framework_handler_ms','context_preparation_ms','selected_resource_count',
                          'memory_wall_ms','memory_matches','memory_stale'))
_MCP_STRINGS = frozenset(('turn','tool','outcome','mode','memory_operation'))


def _small_text(value, limit=256):
    return value is None or type(value) is str and len(value)<=limit and value.isprintable()


def _number(value):
    return value is None or type(value) is int and 0<=value<2**53


def _list_of_text(data, limit=128):
    return data is None or type(data) is list and len(data)<=limit and all(type(v) is str and _small_text(v) for v in data)


def _cached_row(row, thread, binding):
    if (type(row) is not dict or set(row)!=_ROW_STRINGS|_ROW_LISTS|set(_FIELDS)|
            {'task_observations','mcp_observations','recorded_partial_usage','missing','usage_days','unattributed_tokens'} or
            row['session']!=thread or row['status']!='OBSERVED' or row['recorded_partial_usage'] is not None or
            row['role'] not in ('root','child','UNKNOWN') or
            binding is None or (row['project'],row['day'])!=(binding[0],binding[2].isoformat()) or
            not all(_small_text(row[key],4096 if key=='project' else 256) for key in _ROW_STRINGS) or
            not all(_number(row[key]) for key in _FIELDS) or
            not all(_list_of_text(row[key]) for key in _ROW_LISTS)):
        return False
    days=row['usage_days']
    if (type(days) is not dict or len(days)>366 or not _number(row['unattributed_tokens']) or
            not all(re.fullmatch(r'\d{4}-\d{2}-\d{2}',day) and type(frame) is dict and
                    set(frame)=={'total_tokens','input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens'} and
                    all(value is not None and _number(value) for value in frame.values()) for day,frame in days.items())):
        return False
    tasks,mcp=row['task_observations'],row['mcp_observations']
    if not (type(tasks) is list and len(tasks)<=128 and type(mcp) is list and len(mcp)<=128):
        return False
    if not all(type(v) is dict and set(v)==_TASK_NUMBERS|{'turn','outcome'} and
               all(_number(v[key]) for key in _TASK_NUMBERS) and _small_text(v['turn']) and
               v['outcome'] in ('completed','error','unknown','aborted') for v in tasks):
        return False
    if not all(type(v) is dict and set(v)==_MCP_NUMBERS|_MCP_STRINGS|{'selected_resources','shortlisted_resources','memory_cache_hit'} and
               (v['memory_cache_hit'] is None or type(v['memory_cache_hit']) is bool) and
               all(_number(v[key]) for key in _MCP_NUMBERS) and all(_small_text(v[key]) for key in _MCP_STRINGS) and
               _list_of_text(v['selected_resources']) and _list_of_text(v['shortlisted_resources']) for v in mcp):
        return False
    return row['missing']==_metric_gaps(row,True)


class ProjectionCache:
    """Replaceable, local projection. Never contains native event or text payloads."""
    def __init__(self, path):
        self.path=path
        self.entries={}
        self.status='empty'
        self.identity=None
        self.digest=None
        try:
            fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
            with os.fdopen(fd,'rb') as stream:
                info=os.fstat(stream.fileno())
                if (not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_uid!=os.getuid()
                        or info.st_mode&0o077 or info.st_size>_CACHE_LIMIT):
                    raise ValueError('Private cache required')
                raw=stream.read(_CACHE_LIMIT+1)
                data=json.loads(raw)
                if (type(data) is not dict or set(data)!={'version','entries'} or type(data['version']) is not int
                        or data['version'] not in (1,2,_CACHE_VERSION)
                        or type(data['entries']) is not dict or len(data['entries'])>_CACHE_ENTRIES):
                    raise ValueError('Invalid projection version or size')
                self.identity=info
                if data['version']==_CACHE_VERSION:
                    self.entries=data['entries']
                    self.digest=hashlib.sha256(raw).digest()
                    self.status='loaded'
                else:
                    self.status='schema_refresh'
        except FileNotFoundError:
            pass
        except (OSError,ValueError,RecursionError):
            self.status='unavailable'

    def save(self):
        if self.status=='unavailable':
            return
        try:
            data=json.dumps(dict(version=_CACHE_VERSION,entries=self.entries),ensure_ascii=True).encode()
            if hashlib.sha256(data).digest()==self.digest:
                return
            if len(data)>_CACHE_LIMIT or shutil.disk_usage(self.path.parent).free<_STORAGE_RESERVE+2*len(data):
                self.status='storage_limit'
                return
            with tempfile.NamedTemporaryFile(dir=self.path.parent,prefix='.arexon-projection-',delete=False) as stream:
                staged=Path(stream.name)
                try:
                    stream.write(data)
                    stream.close()
                    if self.identity is None:
                        os.link(staged,self.path,follow_symlinks=False)
                    else:
                        fresh=self.path.lstat()
                        if (not os.path.samestat(self.identity,fresh) or
                                (self.identity.st_mtime_ns,self.identity.st_ctime_ns) !=
                                (fresh.st_mtime_ns,fresh.st_ctime_ns)):
                            raise ValueError('The projection cache changed during refresh')
                        os.replace(staged,self.path)
                finally:
                    staged.unlink(missing_ok=True)
        except (OSError,ValueError):
            self.status='unavailable'


class ScanLimit(ValueError):
    pass


class SnapshotChanged(ValueError):
    pass


def _failure_reason(error):
    # Keep exception data out of the report. Only known parser conditions map
    # to fixed reasons; JSON decoding can contain text from the private log.
    if isinstance(error, SnapshotChanged):
        return 'Session changed during capture'
    if isinstance(error, json.JSONDecodeError):
        return 'Invalid native JSON record'
    if isinstance(error, OSError):
        return 'Native file could not be opened or read'
    if isinstance(error, OverflowError):
        return 'Native record exceeds supported numeric bounds'
    message = str(error)
    if message in ('Invalid native usage parameters','Invalid native usage total',
                   'Incomplete counters','Invalid counter','Inconsistent total',
                   'Invalid subsets','Usage reset/schema changed; interval cannot be combined',
                   'Invalid usage'):
        return 'Invalid or inconsistent native token counters'
    if message == 'Session truncated':
        return 'Session changed during capture'
    if message in ('Incomplete canonical header','Untrusted session file','Invalid session log'):
        return 'Native file or canonical header failed validation'
    return 'Native record failed validation'


def inspect_logs(paths, *, log_root, observer, since=None, until=None, project_bindings=None, cache=None,
                 projection=None, collection=None, allow_archives=False, verify_descriptor=None):
    if len(paths) > _MAX_LOGS or not paths and project_bindings is None:
        raise ValueError(f'Select 1–{_MAX_LOGS} session logs')
    if since and until and since > until:
        raise ValueError('Start date must not follow end date')
    root = Path(log_root).absolute()
    budget = _MAX_BYTES
    sessions = {}
    seen = set()
    failures = []
    skips = defaultdict(int)
    archive_decoded_bytes=0
    collection = collection if collection is not None else dict(header_hits=0,session_hits=0,body_snapshots=0)
    projection = projection if projection is not None else {}

    def reserve(size):
        nonlocal budget
        if size > budget:
            raise ScanLimit('Batch byte limit exceeded')
        budget -= size

    for path in paths:
        path = Path(path)
        archived = allow_archives and path.name.endswith('.zst')
        match = _ROLLOUT.fullmatch(path.name.removesuffix('.zst') if archived else path.name)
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
                raise SnapshotChanged('Registered session changed before observation')

        start_day = None
        try:
            descriptor = observer._open_beneath(root, relative)
            cache_key = None
            if cache is not None:
                try:
                    cache_key=_descriptor_key(descriptor,root,relative,('session',binding))
                    known=cache.get(cache_key)
                    if _cached_row(known,thread,binding):
                        projection[cache_key]=known
                        collection['session_hits']+=1
                        sessions[thread]=known
                        os.close(descriptor)
                        continue
                except BaseException:
                    os.close(descriptor)
                    raise
            try:
                info=os.fstat(descriptor)
                oversized = info.st_size > 32*1024*1024
                if verify_descriptor is not None:
                    verify_descriptor(info)
            except (OSError,ValueError):
                os.close(descriptor)
                raise
            if oversized:
                os.close(descriptor)
                skips['session_byte_limit'] += 1
                continue
            collection['body_snapshots']+=1
            if archived:
                result=observer.observe_archive_descriptor(descriptor,thread,reserve=reserve,admit_header=admit_header)
                archive_decoded_bytes+=result['decoded_log_bytes']
            else:
                result=observer._observe_descriptor(descriptor,thread,reserve=reserve,metrics_only=True,
                                                    admit_header=admit_header)
            last_us = result.get('last_record_epoch_us')
            success_us = result['observed_operations'].get('last_arexon_success_epoch_us')
            last_arexon_use = None if success_us is None else (
                _EPOCH + timedelta(microseconds=success_us)).isoformat(timespec='microseconds')
            last_activity = None if last_us is None else (
                _EPOCH + timedelta(microseconds=last_us)).isoformat(timespec='seconds')
        except observer.ArchiveUnavailable:
            skips['archive_reader_unavailable'] += 1
            continue
        except observer.ArchiveLimit:
            archive_decoded_bytes+=32*1024**2
            skips['archive_decoded_byte_limit'] += 1
            continue
        except ScanLimit:
            skips['batch_byte_limit'] += 1
            continue
        except (OSError, ValueError, KeyError, OverflowError) as error:
            failures.append(dict(session=thread, status='ValueError' if isinstance(error,ValueError) else type(error).__name__,
                                 reason=_failure_reason(error)))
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
        mcp=result['mcp_observations']
        complete_mcp=current and result['mcp_observation_complete'] and use!='OUTCOME_UNKNOWN'
        support=[row for row in mcp if row['tool']=='arexon_support' and row['outcome']=='success']
        live_usage=result.get('usage') if not current else None
        row = dict(session=thread, project=identity if binding is None else binding[0], day=day.isoformat(),
                                role=result['session_role'] or 'UNKNOWN',
                                status='OBSERVED' if current else 'PARTIAL',
                                kind=result.get('session_kind'),
                                last_activity=last_activity,last_arexon_use=last_arexon_use,
                                models=result['model_history'] or None,
                                reasoning=result['effort_history'] or None,
                                skills=operations.get('arexon_selected_skills',context.get('skills')), total_tokens=tokens.get('total_tokens'),
                                uncached_input_tokens=(tokens['input_tokens']-tokens['cached_input_tokens']) if tokens else None,
                                cached_input_tokens=tokens.get('cached_input_tokens'), output_tokens=tokens.get('output_tokens'),
                                input_tokens=tokens.get('input_tokens'),reasoning_output_tokens=tokens.get('reasoning_output_tokens'),
                                recorded_partial_usage=live_usage,origin=result['native_origin'],model_wall_ms=None,
                                usage_days=result['usage_days'],unattributed_tokens=result['unattributed_tokens'],
                                native_mcp_completions=result['native_mcp_completions'] if current else None,
                                native_mcp_wall_ms=result['native_mcp_wall_ms'] if current else None,
                                task_observations=result['task_observations'],mcp_observations=mcp,
                                mcp_wall_ms=_metric_sum(mcp,'mcp_wall_ms') if complete_mcp else None,
                                framework_handler_ms=_metric_sum(mcp,'framework_handler_ms') if complete_mcp else None,
                                context_preparation_ms=_metric_sum(support,'context_preparation_ms') if complete_mcp else None,
                                support_text_bytes=_metric_sum(support,'text_bytes') if complete_mcp else None,
                                wall_ms=None if span is None else span//1_000_000,
                                tasks=result.get('completed_tasks') if current else None,
                                task_wall_ms=result.get('completed_task_wall_ms') if current else None,
                                tool_calls=operations.get('tool_calls'),arexon_mcp_calls=observed.get('arexon_mcp_calls'),
                                arexon_use=use,
                                arexon_mcp_requests=observed.get('arexon_mcp_requests'),
                                arexon_mcp_started=observed.get('arexon_mcp_started'),
                                arexon_mcp_succeeded=observed.get('arexon_mcp_succeeded'),
                                arexon_mcp_failed=observed.get('arexon_mcp_failed'),
                                arexon_mcp_unresolved=observed.get('arexon_mcp_unresolved'),
                                memory_repeat_reads=observed.get('memory_repeat_reads'),
                                agents=(len(result['observed_child_ids']) or None) if current else None,
                                review_requests=operations.get('review_requests'), memory_calls=operations.get('memory_calls'))
        row['missing'] = _metric_gaps(row,current)
        sessions[thread]=row
        if cache_key is not None and current:
            projection[cache_key]=row
    rows = sorted(sessions.values(), key=lambda row: (row['day'],row['project'],row['session']))
    return dict(sessions=rows, failures=failures, unknown_roles=sum(row['role']=='UNKNOWN' for row in rows), projects=rollup(rows, 'project'), periods=rollup(rows, 'day'),
                arexon_usage=rollup(rows, 'arexon_use'),
                arexon_usage_scope=('Descriptive grouping by observed arexon_lite MCP evidence in root-session logs. '
                                    'No observed call leaves historical availability unknown. Session totals include all work.'),
                bytes_read_budget_used=_MAX_BYTES-budget, collection=collection, missing_reasons=_MISSING,
                scan_limits=dict(skips), monitor_version=_MONITOR_VERSION, archive_decoded_bytes=archive_decoded_bytes,
                metric_sources=_METRIC_SOURCE,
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
    # Archived rollouts use a flat directory. Scope is confirmed by their header.
    yield from root.glob('rollout-*.jsonl*')
    if since is None or until is None or (until - since).days > 31:
        yield from root.glob('[0-9][0-9][0-9][0-9]/[0-9][0-9]/[0-9][0-9]/rollout-*.jsonl*')
        return
    # Folder dates are in local time. Preserve the adjacent UTC-boundary days
    # while avoiding directory scans outside a bounded report window.
    start = max(date.min.toordinal(), since.toordinal() - 1)
    stop = min(date.max.toordinal(), until.toordinal() + 1)
    for ordinal in range(start, stop + 1):
        day = date.fromordinal(ordinal)
        folder = root / f'{day.year:04d}' / f'{day.month:02d}' / f'{day.day:02d}'
        yield from folder.glob('rollout-*.jsonl*')


def inspect_registered_logs(project_roots, *, log_root, observer, since=None, until=None, project_id=None, headers_only=False, cache=None):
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
    compressed=compressed_examined=0
    compressed_limit=False
    candidates, seen_ids, duplicate_ids = {}, set(), set()
    projection={}
    collection=dict(header_hits=0,session_hits=0,body_snapshots=0)
    headers = header_bytes = unknown_headers = unmatched_hits = 0
    # A cached negative result is valid only for this exact set of registered
    # roots. It carries no path from the unregistered directory.
    registry_scope = hashlib.sha256(json.dumps(sorted(map(str,roots)),ensure_ascii=True).encode()).hexdigest()
    header_label = ('registered-header',registry_scope)
    truncated = False
    for path in _session_paths(root, since, until):
        relative = path.relative_to(root)
        if len(relative.parts)>1:
            try:
                folder_day = date(*map(int, relative.parts[:3]))
            except ValueError:
                continue
            # The filename directories use local dates; the report uses UTC.
            if (since and (since-folder_day).days>1) or (until and (folder_day-until).days>1):
                continue
        # Compressed rollouts only contribute source coverage evidence. Inspect
        # their names in the same directory pass without opening any body.
        if path.name.endswith('.jsonl.zst'):
            if compressed_examined>=_MAX_HEADERS:
                compressed_limit=True
                break
            compressed_examined+=1
            if _ROLLOUT.fullmatch(path.name.removesuffix('.zst')):
                compressed+=1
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
                cache_key=_descriptor_key(fd,root,relative,header_label) if cache is not None else None
                known=cache.get(cache_key) if cache_key is not None else None
                cached=None
                no_match_day=None
                if type(known) is dict and set(known)=={'unmatched_on'}:
                    try:
                        no_match_day=date.fromisoformat(known['unmatched_on'])
                    except (ValueError,TypeError):
                        pass
                elif type(known) is list and len(known)==3 and type(known[2]) is bool:
                    try:
                        cached=_project_header(dict(type='session_meta',timestamp=known[0],
                            payload=dict(id=thread,cwd=known[1],thread_source='subagent' if known[2] else None)),thread)
                    except (ValueError,TypeError,OverflowError):
                        pass
                if no_match_day is not None:
                    day=no_match_day
                    project=None
                    collection['header_hits']+=1
                    unmatched_hits+=1
                    projection[cache_key]={'unmatched_on':day.isoformat()}
                else:
                    if cached is not None:
                        started,cwd,day,auxiliary=cached
                        collection['header_hits']+=1
                    else:
                        available=min(info.st_size,_MAX_HEADER_BYTES,_MAX_DISCOVERY_BYTES-header_bytes)
                        raw=observer.read_native_header(fd,available)
                        started,cwd,day,auxiliary=_project_header(observer.strict(raw),thread)
                    location=Path(cwd)
                    project=next((p for p in (location,*location.parents) if p in roots),None)
                    if cache_key is not None:
                        projection[cache_key]=({'unmatched_on':day.isoformat()} if project is None
                                               else [started.isoformat(),cwd,auxiliary])
            finally:
                try:
                    if info is not None and stat.S_ISREG(info.st_mode):
                        header_bytes+=os.lseek(fd,0,os.SEEK_CUR)
                finally:
                    os.close(fd)
        except (OSError, ValueError, KeyError, OverflowError):
            unknown_headers += 1
            continue
        if (since and day < since) or (until and day > until):
            continue
        if thread in seen_ids:
            duplicate_ids.add(thread)
        seen_ids.add(thread)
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
                          since=since, until=until, project_bindings={thread:item[2] for thread,item in chosen},
                          cache=cache, projection=projection, collection=collection)
    if cache is not None:
        cache.clear()
        cache.update(projection)
    failures = report['failures']
    failures.extend(dict(session=thread, status='DUPLICATE_SESSION_ID') for thread in sorted(duplicate_ids)
                    if any(thread in threads for threads in matched.values()))
    omitted_by_session_limit = 0 if headers_only else max(0,len(selected)-len(chosen))
    report['scan_limits']['session_count_limit'] = omitted_by_session_limit
    reported = defaultdict(int)
    uncertain_roles = set()
    for row in report['sessions']:
        key=roots[Path(row['project'])]
        reported[key] += 1
        if row['role']=='UNKNOWN' or row['status']=='PARTIAL':
            uncertain_roles.add(key)
    counts={key:dict(matched=len(ids),reported=reported[key]) for key,ids in matched.items()}
    partial_rows=sum(row['status']=='PARTIAL' for row in report['sessions'])
    inventory_complete=not (headers_only or truncated or unknown_headers or compressed or compressed_limit)
    covered={str(root) for root,key in roots.items() if inventory_complete and key in counts
             and counts[key]['matched']==counts[key]['reported'] and key not in uncertain_roles}
    report['scanned_projects']=sorted(covered)
    report['scope_projects']=[dict(id=key,project=str(root)) for root,key in roots.items() if key in matched]
    report['project_profiles']=report['scope_projects']
    metrics_incomplete=not headers_only and (len(covered)!=len(matched) or partial_rows)
    report['coverage']=dict(status='PARTIAL' if truncated or unknown_headers or failures or metrics_incomplete or compressed or compressed_limit else 'OBSERVED',
                            headers_only=headers_only,headers=headers,header_bytes=header_bytes,
                            compressed_native_archives=compressed,compressed_inventory_truncated=compressed_limit,
                            unknown_headers=unknown_headers,unmatched_header_cache_hits=unmatched_hits,discovery_limit_reached=truncated,
                            partial_rows=partial_rows,unknown_roles=report['unknown_roles'],projects=counts,
                            omitted_by_session_limit=omitted_by_session_limit)
    for group in report['projects']:
        if group['group'] not in covered:
            for metric in group['metrics'].values():
                if metric['observed']:metric['status']='PARTIAL'
    if len(covered)!=len(matched):
        for group in report['periods']:
            for metric in group['metrics'].values():
                if metric['observed']:metric['status']='PARTIAL'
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
            incomplete=len(values)!=len(rows) or any(row['status']=='PARTIAL' for row in rows)
            if field in ('arexon_mcp_succeeded','arexon_mcp_failed'):
                incomplete=incomplete or any(row['arexon_mcp_unresolved'] for row in rows)
            totals[field] = dict(value=sum(values) if values else None,
                                 status=('UNKNOWN' if not values else 'PARTIAL' if incomplete else 'OBSERVED'),
                                 observed=len(values), sessions=len(rows))
        result.append(dict(group=key, sessions=len(rows), metrics=totals))
    return result


def render(report):
    def cell(value):
        if value is None:
            return 'UNKNOWN (missing source data)'
        if isinstance(value,list):
            return escape(', '.join(value))
        return escape(str(value))

    def table(headers, rows):
        return ('<div><table><thead><tr>'+''.join(f'<th scope="col">{cell(v)}</th>' for v in headers)
                +'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{cell(v)}</td>' for v in row)+'</tr>' for row in rows)
                +'</tbody></table></div>')

    def summary(section):
        return table(('Group','Sessions',*_LABELS), ((row['group'], row['sessions'], *(
            (f"UNKNOWN ({entry['observed']}/{entry['sessions']} observed)" if entry['value'] is None else
             f"≥ {entry['value']} ({entry['observed']}/{entry['sessions']} observed)" if entry['status']=='PARTIAL' else entry['value'])
            for entry in row['metrics'].values())) for row in report[section]))

    session_headers = ('Project','Session','UTC start','Role','Status','Models','Reasoning','Skills',*_LABELS)
    session_fields = ('project','session','day','role','status','models','reasoning','skills',*_FIELDS)
    def fallback_value(row, field):
        value=row[field]
        reason=row.get('missing',{}).get(field)
        return 'UNKNOWN · '+_MISSING[reason] if reason else value

    fallback = ('<p>Enable JavaScript for date filters and detailed task and MCP views.</p>'
                + '<h2>Projects</h2>'+summary('projects')+'<h2>Sessions</h2>'
                + table(session_headers, ([fallback_value(row,field) for field in session_fields] for row in report['sessions'])))
    # JSON inside an HTML script element must not let log fields terminate the element.
    payload = json.dumps(report, ensure_ascii=True).replace('<', r'\u003c')
    template = Path(__file__).with_name('monitor_dashboard.html').read_text(encoding='utf-8')
    return template.replace('/*DATA*/',payload,1).replace('<!--NOSCRIPT-->',fallback,1)


def write_html(path, report, *, refresh=False):
    data = render(report).encode()
    if shutil.disk_usage(path.parent).free < _STORAGE_RESERVE + 2 * len(data):
        raise ValueError('Insufficient free space to refresh the dashboard above the local storage reserve')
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


def observe_collection(report, volume, started, started_cpu):
    """Report only the collection process and the native log volume."""
    rss=free=None
    try:
        import resource
        if sys.platform in ('darwin','linux'):
            rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
    except (ImportError,OSError):
        pass
    try:
        free=shutil.disk_usage(volume).free
    except OSError:
        pass
    report['collection'].update(wall_ms=(time.perf_counter_ns()-started)//1000000,
                                cpu_ms=(time.process_time_ns()-started_cpu)//1000000,
                                process_peak_rss_bytes=rss, log_volume_free_bytes=free)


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
    parser.add_argument('--cache', type=Path, help='Private bounded projection cache for registered logs')
    parser.add_argument('--history-index', type=Path, help='Private SQLite index for the registered session projection')
    parser.add_argument('--history-step', type=int, default=0, help='Index a bounded batch of newly observed or changed logs')
    parser.add_argument('--archived-log-root', type=Path, help='Optional local archive root')
    parser.add_argument('--resource-inventory', type=Path, help='Private admitted resource ID-to-category projection')
    args = parser.parse_args(argv)
    if args.refresh and args.html is None:
        parser.error('--refresh requires --html')
    if (args.project is not None or args.headers_only or args.project_profiles is not None) and args.project_roots is None:
        parser.error('Project selectors and profiles require --project-roots')
    if args.headers_only and args.html:
        parser.error('--headers-only produces a JSON inventory')
    if args.cache is not None and args.project_roots is None:
        parser.error('--cache requires --project-roots')
    if args.cache is not None and args.cache in (args.html,args.project_roots,args.project_profiles):
        parser.error('Choose a dedicated cache path')
    if (args.history_index is not None or args.history_step or args.archived_log_root is not None) and args.project_roots is None:
        parser.error('History requires registered project roots')
    if not 0<=args.history_step<=100:
        parser.error('Choose a history step from 0 to 100 sources')
    if args.project and args.history_step and args.history_index is None:
        parser.error('A project-scoped history update needs a dedicated index')
    if args.history_step and args.history_index is None and args.html is None:
        parser.error('Provide a private history index or Dashboard path for ingestion')
    started=time.perf_counter_ns()
    started_cpu=time.process_time_ns()
    try:
        cache_path=args.cache
        if cache_path is None and args.html is not None and args.project_roots is not None:
            cache_path=args.html.with_name('.'+args.html.name+'.projection.json')
        cache=ProjectionCache(cache_path) if cache_path is not None else None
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
                                           headers_only=args.headers_only,cache=None if cache is None else cache.entries)
            if args.project_profiles is not None:
                descriptor=os.open(args.project_profiles,os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                with os.fdopen(descriptor,'rb') as stream:
                    info=os.fstat(stream.fileno())
                    if not stat.S_ISREG(info.st_mode) or info.st_size>1024*1024:
                        raise ValueError('Expected a bounded project profiles file')
                    profiles=observer.strict(stream.read(1024*1024+1))
                allowed=set(roots.values()) if args.project is None else {roots[args.project]}
                if (type(profiles) is not list or any(type(row) is not dict
                        or not {'project','name','availability','version'} <= set(row) <= {'project','name','availability','version','memory','mcp_configuration'}
                        or any(not isinstance(value,str) or not value.isprintable() for value in row.values())
                        or row['project'] not in roots.values() for row in profiles)):
                    raise ValueError('Project profiles must match the private registered roots')
                report['project_profiles']=[row for row in profiles if row['project'] in allowed]
        history_path=args.history_index
        if history_path is None and args.html and args.project_roots and not (args.headers_only or args.project):
            history_path=args.html.with_name('.'+args.html.name+'.history-v1.sqlite3').absolute()
        if history_path is not None and (args.history_step or history_path.is_file()):
            if history_path in (args.html,args.project_roots,args.project_profiles,cache_path):
                parser.error('Choose a dedicated history path')
            try:
                from sqlite3 import Error as SqliteError
            except ImportError:
                SqliteError=ImportError
            try:
                history_spec=importlib.util.spec_from_file_location('passive_monitor_history',Path(__file__).with_name('monitor_history.py'))
                history=importlib.util.module_from_spec(history_spec)
                sys.modules[history_spec.name]=history
                history_spec.loader.exec_module(history)
                log_roots=[args.log_root.absolute()]
                archive=args.archived_log_root
                if archive is None and args.log_root==Path.home()/'.codex/sessions':
                    default_archive=args.log_root.with_name('archived_sessions')
                    if os.path.lexists(default_archive):
                        archive=default_archive
                if archive is not None and archive.absolute() not in log_roots:
                    log_roots.append(archive.absolute())
                from types import SimpleNamespace
                monitor_api=SimpleNamespace(_session_paths=_session_paths,_project_header=_project_header,
                    inspect_logs=inspect_logs,observe_collection=observe_collection,
                    _ROLLOUT=_ROLLOUT,_MAX_HEADER_BYTES=_MAX_HEADER_BYTES)
                history_roots=roots if args.project is None else {args.project:roots[args.project]}
                report['history']=history.inspect(history_path.absolute(),history_roots,log_roots,monitor_api,observer,
                                                  step=args.history_step)
            except (OSError,ValueError,ImportError,SqliteError) as error:
                if args.history_step:
                    raise ValueError('History update unavailable; the current Dashboard was preserved') from error
                report['history']=dict(status='UNAVAILABLE',sessions=[])
        if args.resource_inventory is not None:
            fd=os.open(args.resource_inventory,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
            with os.fdopen(fd,'rb') as stream:
                info=os.fstat(stream.fileno())
                if (not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode&0o077
                        or info.st_nlink!=1 or info.st_size>128*1024):
                    raise ValueError('Private bounded resource inventory required')
                inventory=observer.strict(stream.read(128*1024+1))
            categories={'SKILL','AGENT','RULE','PROCEDURE','TEMPLATE','COMMAND','WORKFLOW'}
            if (type(inventory) is not dict or len(inventory)>1024 or
                    not all(re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',key) and type(value) is str and value in categories
                            for key,value in inventory.items())):
                raise ValueError('Invalid resource inventory')
            report['resource_inventory']=inventory
        report['collection']['cache_status']=None if cache is None else cache.status
        observe_collection(report, args.log_root, started, started_cpu)
        if args.html:
            write_html(args.html, report, refresh=args.refresh)
        if cache is not None:
            cache.save()
        if args.html is None:
            print(json.dumps(report,indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    return 2 if report['failures'] or any(report['scan_limits'].values()) or report.get('coverage', {}).get('status')=='PARTIAL' else 0


if __name__ == '__main__':
    sys.exit(main())
