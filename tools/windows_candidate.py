"""NTFS publication adapter for the shared C09 candidate planner.

The current candidate and its receipt share a single atomically replaced file.
No durable plan is replayed. A private NTFS directory is pinned throughout
publication. As for the native state namespace, hostile same-user writers are
outside the ownership contract.
"""
import base64
import ctypes
from functools import cache
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import uuid

FORMAT = 'arexon-candidate-switch-ntfs-1'
MAX_CONTROL = 32768
MAX_FRAME = 8 * MAX_CONTROL
RECEIPT = 'candidate-update.json'


def _plain(info):
    return not (stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400)


def path(value):
    raw = os.fspath(value)
    target = Path(raw)
    if (re.match(r'^[A-Za-z]:[\\/]', raw) is None or
            re.search(r'(?:^|[\\/])\.{1,2}(?:[\\/]|$)', raw) or len(raw) > 240
            or re.fullmatch(r'[A-Za-z]:\\', target.anchor) is None or
            any(':' in part or part.endswith((' ', '.')) for part in target.parts[1:])):
        raise ValueError('INVALID_PATH')
    return target


def directory_identity(target):
    target = path(target)
    for folder in (*reversed(target.parents), target):
        info = folder.lstat()
        if not _plain(info) or not stat.S_ISDIR(info.st_mode):
            raise ValueError('REDIRECTED_DIRECTORY')
    return info.st_dev, info.st_ino


@cache
def _backend():
    # The verified Windows maintenance adapter includes the existing native
    # state backend. Keep this pre-admission import out of product startup and
    # of the runtime fingerprint's module search path.
    if 'arexon' in sys.modules:
        from arexon.state import _windows_backend
        return _windows_backend()
    root = Path(__file__).resolve().parents[1] / 'src'
    prior = set(sys.modules)
    sys.path.insert(0, str(root))
    try:
        from arexon.state import _windows_backend
        return _windows_backend()
    finally:
        sys.path.remove(str(root))
        for name in set(sys.modules) - prior:
            if name == 'arexon' or name.startswith('arexon.'):
                del sys.modules[name]


def _observe(target, limit, *, missing=False, private=False):
    import msvcrt
    target = path(target)
    backend = _backend()
    parent = backend.directory(target.parent, private)
    try:
        try:
            handle = backend.open(target, private=private, read=True, source=True)
        except FileNotFoundError:
            if missing:
                return None, None
            raise
        try:
            fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
        except BaseException:
            backend.close_handle(handle)
            raise
        with os.fdopen(fd, 'rb') as file:
            before = backend.source_metadata(handle)
            if before[3] > limit or before[4] != 1 or before[5]:
                raise ValueError('DENIED_CONTROL')
            body = file.read(limit + 1)
            if len(body) != before[3] or backend.source_metadata(handle) != before:
                raise ValueError('CONTROL_DRIFT')
            return body, before
    finally:
        parent.close()


def read(target, limit, *, missing=False):
    return _observe(target, limit, missing=missing)[0]


def encode(config, receipt):
    return json.dumps({'format':FORMAT, 'config':base64.b64encode(config).decode(),
                       'receipt':None if receipt is None else base64.b64encode(receipt).decode()},
                      sort_keys=True, separators=(',', ':')).encode()


def decode(raw):
    def pairs(items):
        value = dict(items)
        if len(value) != len(items):
            raise ValueError('DUPLICATE_CONTROL_KEY')
        return value

    value = json.loads(raw, object_pairs_hook=pairs)
    if (type(value) is not dict or set(value) != {'format', 'config', 'receipt'}
            or value['format'] != FORMAT or type(value['config']) is not str
            or value['receipt'] is not None and type(value['receipt']) is not str):
        raise ValueError('INVALID_WINDOWS_CONTROL')
    config = base64.b64decode(value['config'], validate=True)
    receipt = None if value['receipt'] is None else base64.b64decode(value['receipt'], validate=True)
    if not 0 < len(config) <= MAX_CONTROL or receipt is not None and not 0 < len(receipt) <= 4 * MAX_CONTROL:
        raise ValueError('INVALID_WINDOWS_CONTROL')
    return config, receipt


def control(target):
    return decode(read(target, MAX_FRAME))


def digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


class _OwnedFile:
    limit = MAX_FRAME
    lock_name = 'candidate-switch.lock'
    stage_prefix = 'candidate-stage-'

    def __init__(self, config, *, initial=False):
        self.config = path(config)
        self.directory = _backend().directory(self.config.parent, True)
        self.lock = None
        try:
            self._root_id = directory_identity(self.config.parent)
            backend = self.directory.backend
            with backend.attributes(False) as attrs:
                handle = backend.open_file(str(self.config.parent/self.lock_name),
                                           0x80020000, 0, attrs, 4, 0x00200000, None)
            if handle == ctypes.c_void_p(-1).value:
                raise ctypes.WinError(ctypes.get_last_error())
            self.lock = handle
            metadata = backend.source_metadata(handle)
            if metadata[4] != 1 or metadata[5]:
                raise ValueError('UNSAFE_CANDIDATE_LOCK')
            backend.validate_private(handle)
            self.frame, self.stamp = _observe(self.config, self.limit, missing=initial, private=True)
            if self.frame is not None:
                self.check(self.frame)
                self.verify()
        except BaseException:
            self.close()
            raise

    def close(self):
        if self.lock is not None:
            self.directory.backend.close_handle(self.lock)
            self.lock = None
        self.directory.close()

    def verify(self):
        if directory_identity(self.config.parent) != self._root_id:
            raise ValueError('CONFIG_ROOT_DRIFT')
        frame, stamp = _observe(self.config, self.limit, missing=self.frame is None, private=True)
        if frame != self.frame:
            raise ValueError('CONFIG_PRECONDITION_FAILED')
        if stamp != self.stamp:
            raise ValueError('CONFIG_IDENTITY_DRIFT')

    def publication_identity(self):
        self.verify()
        return (None if self.frame is None else digest(self.frame), self.stamp)

    def publish(self, output, *, on_event=None):
        self.check(output)
        staged = self.config.parent / (self.stage_prefix + uuid.uuid4().hex)
        fd = self.directory.file(staged.name, create=True)
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(output)
                stream.flush()
                os.fsync(stream.fileno())
            if on_event is not None:
                on_event('BEFORE_PUBLISH', self.config.name)
            self.verify()
            if _observe(staged,self.limit,private=True)[0] != output:
                raise ValueError('CANDIDATE_STAGE_DRIFT')
            kernel = ctypes.WinDLL('kernel32', use_last_error=True)
            move = kernel.MoveFileExW
            move.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_ulong]
            move.restype = ctypes.c_int
            # Same pinned directory; no MOVEFILE_COPY_ALLOWED. A failed
            # replacement never marks a partially observed commit as successful.
            flags = 0x8 | (0x1 if self.frame is not None else 0)
            if not move(str(staged), str(self.config), flags):
                raise ctypes.WinError(ctypes.get_last_error())
            observed, stamp = _observe(self.config, self.limit, private=True)
            if observed != output:
                raise ValueError('CANDIDATE_PUBLICATION_DRIFT')
            self.frame, self.stamp = observed, stamp
        finally:
            staged.unlink(missing_ok=True)


class Session(_OwnedFile):
    """Keep the existing candidate and rollback receipt in one atomic frame."""

    check = staticmethod(decode)

    def observed(self):
        if self.frame is None:
            return None, None
        return decode(self.frame)

    def replace(self, config, receipt, *, on_event=None):
        self.publish(encode(config,receipt),on_event=on_event)


class ProjectRegistryFile(_OwnedFile):
    """Reuse the pinned NTFS transaction for raw registry JSON."""

    limit = 256 * 1024
    lock_name = 'projects.json.lock'
    stage_prefix = 'projects-stage-'

    @classmethod
    def read(cls, target):
        return _observe(target,cls.limit,missing=True,private=True)[0]

    @classmethod
    def check(cls, body):
        if not isinstance(body,bytes) or not 1<=len(body)<=cls.limit:
            raise ValueError('REGISTRY_LIMIT')


class ProjectConfigFile(ProjectRegistryFile):
    """Single exact Windows project configuration in an owner-private directory."""

    lock_name = '.arexon-mcp.lock'
    stage_prefix = '.arexon-mcp-stage-'

    def remove(self):
        self.verify()
        if self.frame is not None:
            self.config.unlink()
        self.frame, self.stamp = None, None
        self.verify()
