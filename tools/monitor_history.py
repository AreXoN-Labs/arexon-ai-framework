"""Private, resumable SQLite storage for the existing native monitor projection."""
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import time

MAX_SOURCES = 8192
MAX_EXAMINED = 12000
MAX_STAGE = 100
MAX_SNAPSHOT = 32 * 1024**2
DB_LIMIT = 48 * 1024**2
ROW_LIMIT = 96 * 1024
RESERVE = 30 * 1024**3
_STATES = frozenset({
    'observed','partial','outside_registered_projects','unreadable_header','unreadable_session',
    'session_byte_limit','archive_decoded_byte_limit','batch_byte_limit','projection_byte_limit',
})

SCHEMA = """CREATE TABLE sources(
    location TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, state TEXT NOT NULL,
    payload TEXT
) WITHOUT ROWID"""
SUMMARY_FIELDS = (
    'project','role','kind','status','day','models','reasoning','total_tokens',
    'input_tokens','cached_input_tokens','uncached_input_tokens','output_tokens',
    'reasoning_output_tokens','unattributed_tokens','usage_days','tasks','task_wall_ms',
    'arexon_mcp_requests','arexon_mcp_started','arexon_mcp_calls','arexon_mcp_succeeded',
    'arexon_mcp_failed','arexon_mcp_unresolved','memory_calls','memory_repeat_reads','tool_calls','support_text_bytes',
    'context_preparation_ms','framework_handler_ms','mcp_wall_ms',
)


@dataclass(frozen=True)
class Source:
    root: Path
    relative: Path
    thread: str
    encoding: str
    size: int
    modified: int
    location: str
    fingerprint: str


def _digest(parts):
    raw=json.dumps(parts,sort_keys=True,ensure_ascii=True).encode()
    return hashlib.sha256(raw).hexdigest()


def inventory(roots, monitor):
    """Observe names and descriptor candidates without reading transcript bytes."""
    sources=[]
    excluded=0
    unavailable_roots=0
    examined=0
    truncated=False
    for root in roots:
        try:
            if not root.is_dir() or root.is_symlink() or root.resolve()!=root:
                raise ValueError('Unavailable native log root')
            with os.scandir(root) as entries:
                next(entries,None)
        except (OSError,ValueError):
            unavailable_roots+=1
            continue
        for path in monitor._session_paths(root,None,None):
            examined+=1
            if examined>MAX_EXAMINED:
                truncated=True
                break
            relative=path.relative_to(root)
            if path.name.endswith('.jsonl.zst'):
                encoding='zstd'
                name=path.name.removesuffix('.zst')
            elif path.name.endswith('.jsonl'):
                encoding='jsonl'
                name=path.name
            else:
                excluded+=1
                continue
            match=monitor._ROLLOUT.fullmatch(name)
            if match is None:
                excluded+=1
                continue
            try:
                info=path.lstat()
            except OSError:
                excluded+=1
                continue
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink!=1
                    or any(parent.is_symlink() for parent in path.parents if parent!=root and parent.is_relative_to(root))):
                excluded+=1
                continue
            if len(sources)>=MAX_SOURCES:
                truncated=True
                break
            location=_digest((str(root),str(relative)))
            fingerprint=_digest((location,info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns))
            sources.append(Source(root,relative,match[1],encoding,info.st_size,info.st_mtime_ns,location,fingerprint))
        if truncated:
            break
    return sources,excluded,truncated,unavailable_roots


def _private_file(path):
    info=path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or info.st_nlink!=1
            or info.st_mode&0o077 or info.st_size>DB_LIMIT):
        raise ValueError('Private telemetry index required')


def _connect(path, *, write):
    info=path.parent.lstat()
    if (path.parent.resolve()!=path.parent or not stat.S_ISDIR(info.st_mode)
            or info.st_uid!=os.getuid() or info.st_mode&0o077):
        raise ValueError('Private telemetry index directory required')
    if write and shutil.disk_usage(path.parent).free < RESERVE + 3*DB_LIMIT:
        raise ValueError('Telemetry index storage reserve')
    try:
        _private_file(path)
    except FileNotFoundError:
        if not write:
            raise
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        os.close(fd)
    for suffix in ('-wal','-shm','-journal'):
        sibling=path.with_name(path.name+suffix)
        if os.path.lexists(sibling):
            _private_file(sibling)
    connection=sqlite3.connect(path.as_uri()+('?mode=rw' if write else '?mode=ro'),uri=True,timeout=0.25)
    try:
        connection.setconfig(sqlite3.SQLITE_DBCONFIG_DEFENSIVE,True)
        connection.execute('PRAGMA trusted_schema=OFF')
        if connection.execute('PRAGMA journal_mode').fetchone()!=('delete',):
            raise ValueError('Telemetry index journal mode differs')
        schema=connection.execute('SELECT type,name,sql FROM sqlite_schema ORDER BY name').fetchall()
        if write and not schema:
            connection.execute(SCHEMA)
            schema=[('table','sources',SCHEMA)]
        if schema!=[('table','sources',SCHEMA)]:
            raise ValueError('Unrecognized telemetry index schema')
        if write:
            size=connection.execute('PRAGMA page_size').fetchone()[0]
            effective=connection.execute(f'PRAGMA max_page_count={DB_LIMIT//size}').fetchone()[0]
            if effective>DB_LIMIT//size:
                raise ValueError('Telemetry index exceeds its page limit')
        else:
            connection.execute('PRAGMA query_only=ON')
        return connection
    except BaseException:
        connection.close()
        raise


def _scope(roots):
    return _digest(sorted((key,str(path)) for key,path in roots.items()))


def _source_fingerprint(source,info):
    return _digest((source.location,info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns))


def _verify_source(source,info):
    if (source.fingerprint!=_source_fingerprint(source,info) or not stat.S_ISREG(info.st_mode) or info.st_nlink!=1):
        raise ValueError('Native file changed after inventory')


def _bound_header(source, observer, monitor):
    descriptor=observer._open_beneath(source.root,source.relative)
    with os.fdopen(descriptor,'rb',closefd=True) as physical:
        info=os.fstat(physical.fileno())
        _verify_source(source,info)
        if source.encoding=='jsonl':
            raw=observer.read_native_header(physical.fileno(),min(info.st_size,monitor._MAX_HEADER_BYTES))
        else:
            try:
                from compression import zstd
            except ImportError as error:
                raise observer.ArchiveUnavailable('Standard Zstandard reader unavailable') from error
            try:
                source_input=observer._ArchiveInput(physical, min(info.st_size,4*1024**2))
                with zstd.ZstdFile(source_input,options={zstd.DecompressionParameter.window_log_max:23}) as stream:
                    raw=stream.readline(monitor._MAX_HEADER_BYTES+1)
            except (zstd.ZstdError,EOFError) as error:
                raise ValueError('Invalid compressed header') from error
            if not raw.endswith(b'\n'):
                raise ValueError('Incomplete compressed header')
    return monitor._project_header(observer.strict(raw),source.thread)


def _observe(source, roots, monitor, observer):
    try:
        _,cwd,day,_=_bound_header(source,observer,monitor)
    except observer.ArchiveUnavailable:
        return 'archive_reader_unavailable',None,0
    except (OSError,ValueError,OverflowError):
        return 'unreadable_header',None,0
    current=Path(cwd)
    project=next((str(path) for path in (current,*current.parents) if path in roots),None)
    if project is None:
        return 'outside_registered_projects',None,0
    if source.size>MAX_SNAPSHOT:
        return 'session_byte_limit',None,0
    log=monitor.inspect_logs([source.relative],log_root=source.root,observer=observer,
                            project_bindings={source.thread:(project,cwd,day)},allow_archives=True,
                            verify_descriptor=lambda info:_verify_source(source,info))
    _verify_source(source,(source.root/source.relative).lstat())
    decoded=log['archive_decoded_bytes']
    if not log['sessions']:
        if source.encoding=='zstd':
            decoded=MAX_SNAPSHOT
        return next(iter(log['scan_limits']), 'unreadable_session'),None,decoded
    row=log['sessions'][0]
    # The index has no transcript, tool arguments, resource text or memory value.
    keys=SUMMARY_FIELDS
    selected={key:row[key] for key in keys}
    selected['mcp_details']=[{key:item.get(key) for key in ('tool','outcome','mode','selected_resources','shortlisted_resources',
               'selected_resource_count','memory_operation','text_bytes','mcp_wall_ms','memory_wall_ms','memory_matches','memory_stale','memory_cache_hit')}
               for item in row['mcp_observations']]
    # Keep the existing persisted PI07 schema readable after rollback.
    # The source log retains the concrete tool name, and the index retains its operation.
    for item in selected['mcp_details']:
        if item['tool']=='arexon_memory_read':
            item['tool']='arexon_memory'
    raw=json.dumps(selected,separators=(',',':'),ensure_ascii=True,allow_nan=False)
    if len(raw)>ROW_LIMIT:
        selected.pop('mcp_details')
        selected['details_limited']=True
        raw=json.dumps(selected,separators=(',',':'),ensure_ascii=True,allow_nan=False)
    if len(raw)>ROW_LIMIT:
        return 'projection_byte_limit',None,decoded
    return ('observed' if row['status']=='OBSERVED' else 'partial'),raw,decoded


_TAG=re.compile(r'[A-Za-z0-9._:/-]{1,128}\Z')
_MCP_FIELDS={
    'tool','outcome','mode','selected_resources','shortlisted_resources','selected_resource_count',
    'memory_operation','text_bytes','mcp_wall_ms','memory_wall_ms','memory_matches','memory_stale','memory_cache_hit',
}
_NUMERIC_MCP={'selected_resource_count','text_bytes','mcp_wall_ms','memory_wall_ms','memory_matches','memory_stale'}
_TAG_LISTS={'models','reasoning'}


def _safe_number(value):
    return value is None or type(value) is int and 0<=value<2**53


def _tags(value):
    return value is None or type(value) is list and len(value)<=128 and all(
        type(item) is str and _TAG.fullmatch(item) for item in value)


def _projected_row(raw, projects, observer):
    row=json.loads(raw)
    expected=set(SUMMARY_FIELDS)
    if type(row) is not dict or set(row) not in (expected|{'mcp_details'},expected|{'details_limited'}):
        raise ValueError('Unexpected projection fields')
    if row['project'] not in projects or row['role'] not in ('root','child','UNKNOWN') or row['status'] not in ('OBSERVED','PARTIAL'):
        raise ValueError('Invalid projection binding')
    if row['kind'] not in ('main','subagent','codex-auto-review',None) or type(row['day']) is not str:
        raise ValueError('Invalid projection role or date')
    if date.fromisoformat(row['day']).isoformat()!=row['day']:
        raise ValueError('Invalid projection date')
    if not all(_tags(row[key]) for key in _TAG_LISTS):
        raise ValueError('Invalid settings projection')
    metrics=expected-{'project','role','kind','status','day','usage_days'}-_TAG_LISTS
    if not all(_safe_number(row[key]) for key in metrics):
        raise ValueError('Invalid numeric projection')
    days=row['usage_days']
    if type(days) is not dict or len(days)>366:
        raise ValueError('Invalid calendar projection')
    for day,frame in days.items():
        if date.fromisoformat(day).isoformat()!=day or set(frame)!=set(observer.COUNTS):
            raise ValueError('Invalid projected day')
        observer.counts(frame)
    details=row.get('mcp_details')
    if details is None:
        if row.get('details_limited') is not True:
            raise ValueError('Missing projected tool detail')
        return row
    if type(details) is not list or len(details)>128:
        raise ValueError('Invalid tool detail')
    for item in details:
        if (type(item) is not dict or set(item)!=_MCP_FIELDS
                or item['tool'] not in ('arexon_support','arexon_memory')
                or item['outcome'] not in ('success','failed','unknown')
                or item['mode'] not in ('LIGHT','SMART','DEEP',None)
                or item['memory_operation'] not in (*observer._MEMORY_OPERATIONS,None)
                or not _tags(item['selected_resources']) or not _tags(item['shortlisted_resources'])
                or (item['memory_cache_hit'] is not None and type(item['memory_cache_hit']) is not bool)
                or not all(_safe_number(item[key]) for key in _NUMERIC_MCP)):
            raise ValueError('Invalid tool projection')
    return row


def inspect(path, roots, log_roots, monitor, observer, *, step=0):
    started=time.perf_counter_ns()
    started_cpu=time.process_time_ns()
    if type(step) is not int or not 0<=step<=MAX_STAGE:
        raise ValueError('History step is outside its bound')
    sources,excluded,truncated,unavailable_roots=inventory(log_roots,monitor)
    copies=Counter(source.thread for source in sources)
    unique=[source for source in sources if copies[source.thread]==1]
    scope=_scope(roots)
    registered=set(map(Path,roots.values()))
    reads=0
    read_bytes=0
    decoded_bytes=0
    rows=[]
    projected_bytes=0
    render_omitted=0
    states=Counter()
    invalid=[]
    try:
        with closing(_connect(path,write=bool(step))) as db:
            if step:
                existing=dict(db.execute('SELECT location,fingerprint FROM sources'))
                if not truncated and not unavailable_roots:
                    live={source.location for source in sources}
                    expired=set(existing)-live
                    if expired:
                        with db:
                            db.executemany('DELETE FROM sources WHERE location=?',((key,) for key in expired))
                try:
                    from compression import zstd
                    has_archive=True
                except ImportError:
                    has_archive=False
                pending=[source for source in unique if (source.encoding!='zstd' or has_archive)
                         and existing.get(source.location)!=_digest((scope,source.fingerprint))]
                pending.sort(key=lambda source:(source.modified,source.location),reverse=True)
                for source in pending[:step]:
                    if reads and (time.perf_counter_ns()-started>10*10**9
                                  or read_bytes+min(source.size,MAX_SNAPSHOT)>128*1024**2
                                  or source.encoding=='zstd' and decoded_bytes+MAX_SNAPSHOT+monitor._MAX_HEADER_BYTES>128*1024**2):
                        break
                    if shutil.disk_usage(path.parent).free < RESERVE + 3*DB_LIMIT:
                        break
                    try:
                        condition,payload,inflated=_observe(source,registered,monitor,observer)
                    except (OSError,ValueError,OverflowError):
                        condition,payload,inflated='changed_during_capture',None,MAX_SNAPSHOT if source.encoding=='zstd' else 0
                    if source.encoding=='zstd':
                        decoded_bytes+=inflated+monitor._MAX_HEADER_BYTES
                    reads+=1
                    read_bytes+=min(source.size,MAX_SNAPSHOT)
                    if condition in ('changed_during_capture','archive_reader_unavailable'):
                        continue
                    with db:
                        db.execute('INSERT INTO sources VALUES (?,?,?,?) ON CONFLICT(location) DO UPDATE '
                                   'SET fingerprint=excluded.fingerprint,state=excluded.state,payload=excluded.payload',
                                   (source.location,_digest((scope,source.fingerprint)),condition,payload))
            current={source.location:_digest((scope,source.fingerprint)) for source in unique}
            for location,fingerprint,state,raw in db.execute('SELECT location,fingerprint,state,payload FROM sources'):
                if current.get(location)!=fingerprint:
                    continue
                if state not in _STATES:
                    states['invalid_projection']+=1
                    invalid.append(location)
                    continue
                if state in ('observed','partial'):
                    try:
                        if type(raw) is not str or len(raw)>ROW_LIMIT:
                            raise ValueError('Projection payload bound')
                        row=_projected_row(raw,roots.values(),observer)
                    except (ValueError,TypeError,KeyError,OverflowError,RecursionError):
                        states['invalid_projection']+=1
                        invalid.append(location)
                        continue
                    if projected_bytes+len(raw)>6*1024**2:
                        render_omitted+=1
                    else:
                        rows.append(row)
                        projected_bytes+=len(raw)
                states[state]+=1
            if step and invalid:
                with db:
                    db.executemany("UPDATE sources SET fingerprint='' WHERE location=?",((key,) for key in invalid))
    except FileNotFoundError:
        pass
    result=dict(sessions=rows,available=len(copies),source_files=len(sources),
                duplicates=sum(count>1 for count in copies.values()),excluded=excluded,inventory_truncated=truncated,
                unavailable_roots=unavailable_roots,
                encodings=dict(Counter(source.encoding for source in sources)),states=dict(states),
                processed=sum(states.values())-len(invalid),source_probes=reads,source_size_examined=read_bytes,
                archive_expansion_budget_charged=decoded_bytes,
                render_omitted=render_omitted, bytes_on_disk=path.stat().st_size if path.is_file() else 0)
    monitor.observe_collection(dict(collection=result),path.parent,started,started_cpu)
    return result
