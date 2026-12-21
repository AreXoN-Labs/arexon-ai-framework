"""C02 process-local policy. Only reviewed host code may construct TrustedOperation.

This separates authorization from OS isolation and authentication: an external
operator must admit the actual actor, roots and current ceiling. JSON never does so.
"""
from contextlib import contextmanager
from contextvars import ContextVar
import os
from pathlib import Path
import re
import stat
import sys
from threading import Lock
import time
from arexon.contracts.validation import ContractError, canonical, identity, validate_record

ACTIONS = frozenset(('runtime.inspect','project.resolve','source.read','source.retain','metadata.read',
                     'state.read','state.write','state.create','evidence.attach','evidence.evaluate',
                     'review.attest','config.trust','export.prepare','publication.send','install.apply','execution.launch'))
# Later action names are recognized but their execution is not provided by BP02.
EXECUTABLE = frozenset(('project.resolve','source.read','metadata.read','state.read','state.write','state.create'))


class PolicyError(ContractError):
    def __init__(self, reason):
        self.reason=reason  # Fixed core strings only; no input payloads.
        super().__init__('DENIED')


def denied(reason='Invalid trusted scope or capability'):
    raise PolicyError(reason)


def portable_path(value):
    """Strict portable ASCII subset; unsupported Unicode/case aliases are not normalized."""
    if (type(value) is not str or len(value)>2048 or not value
            or any(not re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9_.-]*', part) or part.endswith(('.', ' '))
                   or part.split('.')[0].upper() in {'CON','PRN','AUX','NUL',*[f'COM{i}' for i in range(10)],*[f'LPT{i}' for i in range(10)]}
                   for part in value.split('/'))):
        denied()
    return value.split('/')


class Capability:
    __slots__ = ('_operation','_key','_scope','_generation')
    def __init__(self, operation, key, scope, token):
        if token is not operation._mint:
            denied()
        self._operation, self._key, self._scope = operation, key, scope
        self._generation = operation._generation
    def __reduce__(self):
        raise TypeError('Capabilities cannot be serialized')
    def __copy__(self):
        raise TypeError('Capabilities cannot be copied')
    __deepcopy__ = lambda self, memo: self.__copy__()


class TrustedOperation:
    """Trusted in-process host entry, never a deserializer or a Markdown/config loader.

    grants/host_ceiling are exact (action, resource, source/config scope digest)
    triples authenticated outside this process. No wildcards or privilege inference.
    Caller protects root/runtime against hostile concurrent writes. POSIX source
    reads use anchored no-follow descriptors. On Windows the trusted host must
    explicitly enable the read-only local NTFS backend.
    """
    def __init__(self, *, project, root, actor, grants=(), host_ceiling=(), policy_digest,
                 config_digest, deadline_ms=1000, repository=None, windows_sources=False):
        validate_record(project)
        if project['record_type'] != 'Project':
            denied()
        if type(deadline_ms) is not int or not 1<=deadline_ms<=600000:
            raise ContractError()
        if type(windows_sources) is not bool:
            raise ContractError()
        if type(actor) is not str or not actor or len(actor)>128:
            denied()
        for value in (policy_digest,config_digest):
            if type(value) is not str or re.fullmatch('sha256:[0-9a-f]{64}',value) is None:
                raise ContractError()
        self.project_bytes = canonical(project)
        self.project = project.copy()
        self.actor = actor
        self.policy_digest, self.config_digest = policy_digest, config_digest
        self.repository = repository
        self._binding = (actor,policy_digest,config_digest,repository)
        self._deadline = time.monotonic() + deadline_ms/1000
        self._generation, self._mint, self._closed, self._cancelled = 0, object(), False, False
        self._issued = set()
        self._grants, self._ceiling = frozenset(grants), frozenset(host_ceiling)
        for key in self._grants | self._ceiling:
            if type(key) is not tuple or len(key)!=3 or key[0] not in ACTIONS or type(key[1]) is not str or not key[1] or type(key[2]) is not str or re.fullmatch('sha256:[0-9a-f]{64}',key[2]) is None:
                raise ContractError()
        self._root = os.fspath(root)
        if not os.path.isabs(self._root):
            denied()
        self._root_fd = None
        self._windows_root = None
        self._windows_actions = frozenset()
        self._root_identity = None
        if os.name == 'posix' and os.open in os.supports_dir_fd and hasattr(os,'O_NOFOLLOW'):
            fd = scoped_directory(self._root)
            anchored = fd is not None
            if not anchored:
                fd=os.open('/',os.O_RDONLY|os.O_DIRECTORY)
            try:
                if not anchored:
                    for part in self._root.split('/')[1:]:
                        if part in ('','.','..'):denied()
                        child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
                        os.close(fd);fd=child
                self._root_fd=fd
                info=os.fstat(fd);self._root_identity=(info.st_dev,info.st_ino)
            except BaseException:
                os.close(fd)
                raise
        elif os.name == 'nt':
            available = {'state.read', 'state.write', 'state.create'}
            source_actions = {'source.read', 'metadata.read', 'project.resolve'}
            if windows_sources:
                available.update(source_actions)
            self._windows_actions = frozenset(action for action, _, _ in self._grants & self._ceiling
                                              if action in available)
            if self._windows_actions:
                from arexon.state import _windows_backend
                scope = _SCOPE.get()
                source = bool(source_actions & self._windows_actions)
                if scope is not None and Path(self._root).is_relative_to(scope.path):
                    root = scope.windows_directory(self._root, source=source)
                else:
                    root = _windows_backend().directory(self._root, False, source=source)
                try:
                    self._root_identity = root.identity()
                    self._windows_root = root
                except BaseException:
                    root.close()
                    raise

    def __enter__(self):
        try:
            self.check_current()
            return self
        except BaseException:
            self.close()
            raise
    def __exit__(self, *exc):
        self.close()
    def __reduce__(self):
        raise TypeError('Operations cannot be serialized')
    def close(self):
        if not self._closed:
            self._closed=True
            self._issued.clear()
            if self._root_fd is not None:os.close(self._root_fd)
            if self._windows_root is not None:self._windows_root.close()
    def revoke(self):
        self._generation+=1
        self._issued.clear()
    def cancel(self):
        self._cancelled=True
        self.revoke()
    def check_current(self):
        if (self._closed or self._cancelled or time.monotonic()>=self._deadline or canonical(self.project)!=self.project_bytes
                or (self.actor,self.policy_digest,self.config_digest,self.repository)!=self._binding):
            denied()
        if self._root_fd is not None:
            info=os.fstat(self._root_fd)
            if (info.st_dev,info.st_ino)!=self._root_identity:denied()
        if self._windows_root is not None and self._windows_root.identity() != self._root_identity:
            denied()
        return True
    def authorize(self, action, resource, scope, request=None):
        self.check_current()
        if action not in ACTIONS:raise ContractError('UNSUPPORTED')
        key=(action,resource,scope)
        if action not in EXECUTABLE:raise ContractError('UNSUPPORTED')
        if key not in self._grants:denied('No explicit operator grant')
        if key not in self._ceiling:denied('Current host ceiling forbids the operation')
        if request is not None:
            validate_record(request)
            if (request['record_type']!='Permission' or request['record_class']!='REQUEST'
                    or request['decision']!='PENDING' or request['actor']['actor_id']!=self.actor
                    or request['project_id']!=self.project['project_id']
                    or request['instance_id']!=self.project['origin_instance_id']
                    or request['policy_digest']!=self.policy_digest
                    or (request['action'],request['resource_id'],request['scope_digest'])!=key):
                denied()
        cap=Capability(self,key,scope,self._mint);self._issued.add(cap)
        return cap
    def require(self, cap, action, resource, scope):
        self.check_current()
        key=(action,resource,scope)
        if (type(cap) is not Capability or cap not in self._issued or cap._operation is not self
                or cap._key!=key or cap._scope!=scope or cap._generation!=self._generation
                or key not in self._grants or key not in self._ceiling):
            denied()
        if self._root_fd is None and action not in self._windows_actions:
            raise ContractError('UNAVAILABLE')
    def resolve(self, cap):
        self.require(cap,'project.resolve',self.project['root_id'],identity(self.project))
        return self.project.copy()


_SCOPE = ContextVar('arexon_project_scope', default=None)
_FLAGS = os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0) | getattr(os, 'O_NOFOLLOW', 0)


def _identity(fd):
    info = os.fstat(fd)
    return (info.st_dev, info.st_ino)


def _walk(fd, parts, *, exact=None):
    try:
        for part in parts:
            if part in ('', '.', '..'):
                raise ContractError('DENIED')
            if exact is not None:
                exact(fd, part)
            child = os.open(part, _FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def _open(path):
    if (os.name != 'posix' or not hasattr(os, 'O_NOFOLLOW') or
            os.open not in os.supports_dir_fd or path.anchor != '/'):
        raise ContractError('UNAVAILABLE')
    return _walk(os.open('/', _FLAGS), path.parts[1:])


def durable_identity(info, *, fd=None):
    birth = getattr(info, 'st_birthtime_ns', None)
    if birth is None and hasattr(info, 'st_birthtime'):
        birth = int(info.st_birthtime * 1_000_000_000)
    if birth is None and sys.platform == 'linux' and fd is not None:
        import ctypes
        import struct

        # Linux UAPI struct statx is 256 bytes. stx_mask and stx_btime are
        # at offsets 0 and 80. AT_EMPTY_PATH binds the query to the held fd.
        buffer = ctypes.create_string_buffer(256)
        statx = getattr(ctypes.CDLL(None), 'statx', None)
        statx_btime = 0x800
        if statx is not None:
            statx.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int,
                              ctypes.c_uint, ctypes.c_void_p)
            statx.restype = ctypes.c_int
            if statx(fd, b'', 0x1000, statx_btime, buffer) == 0:
                mask, = struct.unpack_from('=I', buffer)
                seconds, nanos = struct.unpack_from('=qI', buffer, 80)
                if mask & statx_btime and nanos < 1_000_000_000:
                    birth = seconds * 1_000_000_000 + nanos
    if birth is None or info.st_ino <= 0:
        raise ContractError('UNAVAILABLE')
    return (info.st_dev, info.st_ino, birth)


class ProjectScope:
    """Hold the original directory. Fresh pathname lookup can only deny access."""

    def __init__(self, path, *, expected=None, origin=None):
        self.path = Path(path)
        self.origin = self.path if origin is None else Path(origin)
        self._lock = Lock()
        self.fd = None
        self._windows = None
        if os.name == 'nt':
            from arexon.state import _windows_backend
            self._windows = _windows_backend().directory(self.path, False)
        else:
            self.fd = _open(self.path)
        try:
            self.identity = self._windows.identity() if self._windows is not None else _identity(self.fd)
            if expected is not None and self.durable_identity() != tuple(expected):
                raise ContractError('DENIED')
        except BaseException:
            self.close()
            raise

    def durable_identity(self):
        with self._lock:
            if self._windows is not None:
                return self._windows.durable_identity()
            if self.fd is None:
                raise ContractError('DENIED')
            return durable_identity(os.fstat(self.fd), fd=self.fd)

    def close(self):
        with self._lock:
            if self._windows is not None:
                self._windows.close()
                self._windows = None
            if self.fd is not None:
                os.close(self.fd)
                self.fd = None

    def duplicate(self):
        with self._lock:
            if self.fd is None:
                raise ContractError('DENIED')
            return os.dup(self.fd)

    def windows_directory(self, path, *, source):
        path = Path(path)
        # Keep the no-delete scope handles live until the operation owns its
        # own full set. A concurrent close cannot interpose a replacement.
        with self._lock:
            if self._windows is None or not path.is_relative_to(self.path):
                raise ContractError('DENIED')
            return self._windows.backend.directory(path, False, source=source)

    def check(self):
        if os.name == 'nt':
            with self._lock:
                if self._windows is None:
                    raise ContractError('DENIED')
                fresh = self._windows.backend.directory(self.path, False)
                try:
                    if fresh.identity() != self.identity:
                        raise ContractError('DENIED')
                finally:
                    fresh.close()
            return
        fresh = _open(self.path)
        try:
            if _identity(fresh) != self.identity:
                raise ContractError('DENIED')
        finally:
            os.close(fresh)

    @contextmanager
    def activate(self):
        self.check()
        token = _SCOPE.set(self)
        try:
            yield
            self.check()
        finally:
            _SCOPE.reset(token)


def scoped_directory(path, *, exact=None):
    """Return a project-relative descriptor, or None for non-project IO."""
    scope = _SCOPE.get()
    path = Path(path)
    if scope is None or not path.is_relative_to(scope.path):
        return None
    scope.check()
    return _walk(scope.duplicate(), path.relative_to(scope.path).parts, exact=exact)

def catalog_origin(path):
    """Only the admitted owner operation may preserve a legacy memory namespace."""
    scope = _SCOPE.get()
    path = Path(path)
    return scope.origin if scope is not None and scope.path == path else path
