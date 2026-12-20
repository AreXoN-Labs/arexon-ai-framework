"""C03 same-handle metadata snapshots, no retention, subprocess or source execution.

POSIX uses no-follow directory descriptors. The Windows reader uses pinned
local NTFS handles under an explicitly admitted operation.
Git support is deliberately bounded to local loose objects, no fetch/filter/hooks.
"""
import hashlib
import os
import re
import stat
import zlib
from contextlib import ExitStack
from arexon.contracts.validation import ContractError, identity, validate_record
from arexon.policies import portable_path
from arexon.readers import windows_entry

MAX_SOURCE_BYTES = 16*1024*1024


def _unchanged(info):
    return (info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns,info.st_nlink)


class _MissingEntry(FileNotFoundError):
    """The exact locator is absent under the held directory."""


def _exact_entry(directory, name, *, allow_missing=False):
    with os.scandir(directory) as entries:
        for index, entry in enumerate(entries):
            if index >= 16384:raise ContractError('INCOMPLETE')
            if entry.name == name:return
    if allow_missing:
        try:
            os.stat(name, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            raise _MissingEntry(_unchanged(os.fstat(directory)), name) from None
    raise ContractError('DENIED')


def _open(operation, parts, *, allow_missing=False):
    fd=os.dup(operation._root_fd)
    try:
        for part in parts[:-1]:
            _exact_entry(fd,part,allow_missing=allow_missing)
            child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
            os.close(fd);fd=child
        _exact_entry(fd,parts[-1],allow_missing=allow_missing)
        file=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        return fd,file
    except BaseException:
        os.close(fd)
        raise


def _read_windows(operation, parts, limit, *, allow_missing):
    import msvcrt

    root = operation._windows_root
    if root is None or 'source.read' not in operation._windows_actions:
        raise ContractError('UNAVAILABLE')
    backend = root.backend
    path, parent = root.path, root.handles[-1]
    with ExitStack() as held:
        for index, name in enumerate(parts):
            operation.check_current()
            directory = index < len(parts) - 1
            options = dict(directory=directory, read=not directory, git_directory=index == 0)
            previous = backend.source_metadata(parent) if allow_missing else None
            try:
                path, handle = windows_entry(backend, path, name, **options)
            except FileNotFoundError:
                if not allow_missing:
                    raise
                # Check twice against the same no-delete-share parent. A
                # case-insensitive alias produces a denial, never absence.
                try:
                    _, alternate = windows_entry(backend, path, name, **options)
                except FileNotFoundError:
                    if previous != backend.source_metadata(parent):
                        raise ContractError('DRIFT') from None
                    operation.check_current()
                    return None
                else:
                    backend.close_handle(alternate)
                    raise ContractError('DRIFT')
            if directory:
                held.callback(backend.close_handle, handle)
                parent = handle
                continue
            try:
                fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
            except BaseException:
                backend.close_handle(handle)
                raise
            held.callback(os.close, fd)  # The CRT owns the same native handle.
        before = backend.source_metadata(handle)
        if before[4] != 1:
            raise ContractError('DENIED')
        if before[3] > limit:
            raise ContractError('INCOMPLETE')
        data = _read_bytes(operation, fd, limit)
        if before != backend.source_metadata(handle):
            raise ContractError('DRIFT')
        operation.check_current()
        return data


def _read_bytes(operation, fd, limit):
    data = bytearray()
    while True:
        operation.check_current()
        chunk = os.read(fd, min(65536, limit + 1 - len(data)))
        if not chunk:
            return bytes(data)
        data.extend(chunk)
        if len(data) > limit:
            raise ContractError('INCOMPLETE')


def _read(operation, parts, limit, *, allow_missing=False):
    """Return bounded same-opened bytes; no public retention or callback of raw data."""
    parent=file=None
    try:
        if os.name == 'nt':
            return _read_windows(operation, parts, limit, allow_missing=allow_missing)
        operation.check_current()
        try:
            parent,file=_open(operation,parts,allow_missing=allow_missing)
        except _MissingEntry as first:
            # A detached ancestor could still appear empty on an open descriptor.
            # Rewalk before treating absence as a current source observation.
            try:
                parent,file=_open(operation,parts,allow_missing=True)
            except _MissingEntry as second:
                if first.args!=second.args:raise ContractError('DRIFT') from None
            else:
                raise ContractError('DRIFT')
            root_info=os.stat(operation._root,follow_symlinks=False)
            if (root_info.st_dev,root_info.st_ino)!=operation._root_identity:raise ContractError('DRIFT')
            operation.check_current()
            return None
        before=os.fstat(file)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1:raise ContractError('DENIED')
        if before.st_size>limit:raise ContractError('INCOMPLETE')
        data=_read_bytes(operation,file,limit)
        if _unchanged(before)!=_unchanged(os.fstat(file)):raise ContractError('DRIFT')
        # Rewalk under the original anchor to detect intermediate/file-name swaps.
        check_parent,check_file=_open(operation,parts)
        try:
            if _unchanged(before)!=_unchanged(os.fstat(check_file)):raise ContractError('DRIFT')
        finally:
            os.close(check_file);os.close(check_parent)
        # Detect replacement of the root locator itself without using it for data reads.
        root_info=os.stat(operation._root,follow_symlinks=False)
        if (root_info.st_dev,root_info.st_ino)!=operation._root_identity:raise ContractError('DRIFT')
        operation.check_current()
        return data
    except (OSError,ValueError) as error:
        if isinstance(error,ContractError):raise
        raise ContractError('DENIED') from None
    finally:
        if file is not None:os.close(file)
        if parent is not None:os.close(parent)


def _source(operation, cap, source):
    validate_record(source)
    if (source['record_type']!='Source' or source['project_id']!=operation.project['project_id']
            or source['retention']!='METADATA_ONLY' or source['trust_role']!='UNTRUSTED_DATA'):
        raise ContractError('DENIED')
    operation.require(cap,'source.read',source['locator'],identity(source))
    return portable_path(source['locator'])


def _verify(source, raw):
    if len(raw)!=source['byte_length'] or 'sha256:'+hashlib.sha256(raw).hexdigest()!=source['digest']:
        raise ContractError('DRIFT')
    if source['encoding']=='UTF-8':
        try:
            text=raw.decode('utf-8',errors='strict')
            if '\0' in text:raise ValueError()
        except (UnicodeError,ValueError):raise ContractError('INVALID_INPUT') from None


def read_file(operation, cap, source):
    """Verified in-memory FILE bytes for trusted paging; no disk retention/grant."""
    parts=_source(operation,cap,source)
    if source['source_kind']!='FILE' or source['git_provenance'] is not None or source['repository_revision'] is not None:
        raise ContractError('UNSUPPORTED')
    if source['observation_scope']!='BYTES_READ_SAME_HANDLE':raise ContractError('INVALID_INPUT')
    raw=_read(operation,parts,MAX_SOURCE_BYTES)
    _verify(source,raw)
    operation.require(cap,'source.read',source['locator'],identity(source))
    return raw


def snapshot(operation, cap, source):
    """Return only verified Source metadata. Input claims never become grants."""
    read_file(operation,cap,source)
    return source.copy()


def _object(operation, oid, fmt):
    if type(oid) is not str or re.fullmatch('[0-9a-f]{'+('40' if fmt=='sha1' else '64')+'}',oid) is None:
        raise ContractError('INVALID_INPUT')
    compressed=_read(operation,['.git','objects',oid[:2],oid[2:]],MAX_SOURCE_BYTES)
    try:
        inflater=zlib.decompressobj()
        data=inflater.decompress(compressed,MAX_SOURCE_BYTES+129)
        if not inflater.eof or inflater.unused_data or inflater.unconsumed_tail:raise ValueError()
        header,body=data.split(b'\0',1);kind,length=header.split(b' ',1)
        if length!=str(len(body)).encode() or len(body)>MAX_SOURCE_BYTES:raise ValueError()
        if hashlib.new(fmt,data).hexdigest()!=oid:raise ValueError()
        return kind,body
    except (ValueError,zlib.error):raise ContractError('DRIFT') from None


def git_snapshot(operation, cap, source):
    parts=_source(operation,cap,source)
    p=source['git_provenance']
    if source['source_kind']!='GIT_BLOB' or p is None:raise ContractError('INVALID_INPUT')
    if operation.repository!=(p['repository_id'],p['object_format'],p['commit_oid']):raise ContractError('DRIFT')
    if p['path']!=source['locator']:raise ContractError('DRIFT')
    kind,commit=_object(operation,p['commit_oid'],p['object_format'])
    if kind!=b'commit' or commit.split(b'\n',1)[0]!=b'tree '+p['tree_oid'].encode():raise ContractError('DRIFT')
    tree=p['tree_oid'];width=20 if p['object_format']=='sha1' else 32
    for index,part in enumerate(parts):
        kind,body=_object(operation,tree,p['object_format'])
        if kind!=b'tree':raise ContractError('DRIFT')
        pos=0;entries={}
        while pos<len(body):
            try:
                end=body.index(b'\0',pos);mode,name=body[pos:end].split(b' ',1)
                oid=body[end+1:end+1+width]
                if len(oid)!=width or name in entries or b'/' in name or not name:raise ValueError()
                entries[name]=(mode,oid.hex());pos=end+1+width
            except ValueError:raise ContractError('DRIFT') from None
        if part.encode() not in entries:raise ContractError('DRIFT')
        mode,tree=entries[part.encode()]
        if mode not in ((b'100644',b'100755') if index==len(parts)-1 else (b'40000',)):
            raise ContractError('DENIED')
    if tree!=p['blob_oid']:raise ContractError('DRIFT')
    kind,raw=_object(operation,tree,p['object_format'])
    if kind!=b'blob':raise ContractError('DRIFT')
    _verify(source,raw)
    operation.require(cap,'source.read',source['locator'],identity(source))
    return source.copy()
