"""C06 owned SQLite metadata store. External trusted host admission is mandatory.

SQLite reopens canonical paths: the operator must exclude hostile same-user/native
writers to the private namespace and its ancestors. This is not a custom safe VFS.
Only the current local filesystem profile is admitted. No arbitrary DB imports.
"""
from contextlib import contextmanager, ExitStack
from datetime import datetime, timezone
from functools import cache
import hashlib
import os
from pathlib import Path
import re
import stat
import time
import threading
import uuid
import weakref
from arexon.contracts.validation import ContractError, canonical, identity, strict_json, validate_record

APPLICATION_ID=0x4152584e
MAX_INT=9007199254740991
_SQLITE_BUSY_SECONDS = 2.0
TABLES={'schema_migrations','projects','records','record_edges','operations','artifact_objects','artifact_leases','generations','eligibility'}
RELATIONS={'DERIVED_FROM','REQUIRES','OBSERVES','REVIEWS','INVALIDATES','ARTIFACT_REF','RETENTION_REF'}


# C06 owns every on-disk SQLite connection in this process. A raw close() on
# any descriptor of the same inode can cancel POSIX locks held by SQLite. Keep
# short registry/raw-I/O sections mutually exclusive; never raw-open a live inode.
_SQLITE_FILES=threading.RLock()
_LIVE_INODES={}


def _release_inode(key):
    with _SQLITE_FILES:
        count=_LIVE_INODES[key]-1
        if count:_LIVE_INODES[key]=count
        else:del _LIVE_INODES[key]


def _fail(code='DENIED'):
    raise ContractError(code)


def _sqlite():
    try:
        import sqlite3
    except ImportError:
        _fail('UNAVAILABLE')
    return sqlite3


class SQLiteBuild:
    """Process-local, host-pinned build witness; inspection alone is not trust.

    Host must separately admit native loader/filesystem libraries. This witness
    detects identity drift and missing capabilities, not vendor authenticity.
    """
    def __init__(self,source_id,compile_options):
        self.source_id=source_id;self.compile_options=tuple(sorted(compile_options))
        self.digest=identity({'source_id':source_id,'compile_options':list(self.compile_options)})
        self.check()
    def __reduce__(self):raise TypeError('SQLite admission cannot be serialized')
    def check(self):
        sqlite=_sqlite()
        if sqlite.sqlite_version_info<(3,51,3):_fail('UNAVAILABLE')
        con=sqlite.connect(':memory:',autocommit=True)
        try:
            source=con.execute('SELECT sqlite_source_id()').fetchone()[0]
            options=tuple(sorted(row[0] for row in con.execute('PRAGMA compile_options')))
            if source!=self.source_id or options!=self.compile_options or self.digest!=identity({'source_id':self.source_id,'compile_options':list(self.compile_options)}):_fail('DRIFT')
            _configure(con,True)
            con.execute('CREATE TABLE probe(v TEXT CHECK(json_valid(v))) STRICT')
            con.execute('INSERT INTO probe VALUES(?)',('{}',))
            if con.execute('SELECT json_extract(v,?) FROM probe',('$',)).fetchone()!=('{}',) or not hasattr(con,'backup'):_fail('UNAVAILABLE')
        except sqlite.Error:_fail('UNAVAILABLE')
        finally:con.close()
        return True


def _identity(info):return (info.st_dev,info.st_ino)


def _windows_component(name):
    if (not re.fullmatch(r'[A-Za-z0-9_. -]+', name) or name.endswith(('.', ' '))
            or re.fullmatch(r'(?i:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])', name.split('.')[0])):
        _fail()
    return name


@cache
def _windows_backend():
    return _WindowsState()


class _WindowsState:
    """Hold each NTFS ancestor against rename and inspect the opened objects.

    The caller still excludes hostile processes running as the same user.
    SQLite owns its usual native VFS and opens names inside the pinned namespace.
    """

    def __init__(self):
        import ctypes as c
        from ctypes import wintypes as w

        self.c, self.w = c, w
        kernel = c.WinDLL('kernel32', use_last_error=True)
        advapi = c.WinDLL('advapi32', use_last_error=True)
        ptr, dword, boolean = c.c_void_p, w.DWORD, w.BOOL
        outptr, outdword = c.POINTER(ptr), c.POINTER(dword)

        def bind(library, name, result, *args):
            function = getattr(library, name)
            function.argtypes, function.restype = args, result
            return function

        self.open_file = bind(kernel, 'CreateFileW', ptr, w.LPCWSTR, dword, dword, ptr, dword, dword, ptr)
        self.close_handle = bind(kernel, 'CloseHandle', boolean, ptr)
        self.get_attributes = bind(kernel, 'GetFileInformationByHandleEx', boolean, ptr, c.c_int, ptr, dword)
        self.create_directory = bind(kernel, 'CreateDirectoryW', boolean, w.LPCWSTR, ptr)
        self.drive_type = bind(kernel, 'GetDriveTypeW', w.UINT, w.LPCWSTR)
        self.final_name = bind(kernel, 'GetFinalPathNameByHandleW', dword, ptr, w.LPWSTR, dword, dword)
        self.volume_info = bind(kernel, 'GetVolumeInformationW', boolean, w.LPCWSTR, w.LPWSTR, dword,
                                outdword, outdword, outdword, w.LPWSTR, dword)
        self.local_free = bind(kernel, 'LocalFree', ptr, ptr)
        process = bind(kernel, 'GetCurrentProcess', ptr)
        open_token = bind(advapi, 'OpenProcessToken', boolean, ptr, dword, outptr)
        get_token = bind(advapi, 'GetTokenInformation', boolean, ptr, c.c_int, ptr, dword, outdword)
        self.equal_sid = bind(advapi, 'EqualSid', boolean, ptr, ptr)
        sid_string = bind(advapi, 'ConvertSidToStringSidW', boolean, ptr, outptr)
        self.security_info = bind(advapi, 'GetSecurityInfo', dword, ptr, c.c_int, dword,
                                  outptr, outptr, outptr, outptr, outptr)
        self.get_ace = bind(advapi, 'GetAce', boolean, ptr, dword, outptr)
        self.descriptor_control = bind(advapi, 'GetSecurityDescriptorControl', boolean, ptr,
                                       c.POINTER(w.WORD), outdword)
        self.convert = bind(advapi, 'ConvertStringSecurityDescriptorToSecurityDescriptorW',
                            boolean, w.LPCWSTR, dword, outptr, outdword)

        token = ptr()
        if not open_token(process(), 8, c.byref(token)):
            raise c.WinError(c.get_last_error())
        try:
            size = dword()
            get_token(token, 1, None, 0, c.byref(size))  # TokenUser
            if not 0 < size.value <= 4096:
                _fail('UNAVAILABLE')
            self.token_user = c.create_string_buffer(size.value)
            if not get_token(token, 1, self.token_user, size.value, c.byref(size)):
                raise c.WinError(c.get_last_error())
            self.user_sid = ptr.from_buffer(self.token_user).value
            sid = ptr()
            if not sid_string(self.user_sid, c.byref(sid)):
                raise c.WinError(c.get_last_error())
            try:
                self.user_text = c.wstring_at(sid)
            finally:
                self.local_free(sid)
        finally:
            self.close_handle(token)

    def validate_private(self, handle, *, protected=False):
        c = self.c
        owner, acl, descriptor = (c.c_void_p() for _ in range(3))
        status = self.security_info(handle, 1, 5, c.byref(owner), None,
                                    c.byref(acl), None, c.byref(descriptor))
        try:
            if status or not owner.value or not acl.value or not self.equal_sid(owner, self.user_sid):
                _fail()
            if protected:
                control, revision = self.w.WORD(), self.w.DWORD()
                if not self.descriptor_control(descriptor, c.byref(control), c.byref(revision)) or not control.value & 0x1000:
                    _fail()
            size = c.c_ushort.from_address(acl.value + 2).value
            count = c.c_ushort.from_address(acl.value + 4).value
            if size < 8 or not 1 <= count <= 32:
                _fail()
            for index in range(count):
                ace = c.c_void_p()
                if not self.get_ace(acl, index, c.byref(ace)):
                    _fail()
                # Ordinary ACCESS_ALLOWED_ACE only, with SID immediately after mask.
                if not acl.value + 8 <= ace.value <= acl.value + size - 16:
                    _fail()
                length = c.c_ushort.from_address(ace.value + 2).value
                if (c.c_ubyte.from_address(ace.value).value != 0
                        or not 16 <= length <= acl.value + size - ace.value
                        or 16 + 4 * c.c_ubyte.from_address(ace.value + 9).value != length
                        or not self.equal_sid(ace.value + 8, self.user_sid)):
                    _fail()
        finally:
            if descriptor.value:
                self.local_free(descriptor)

    @contextmanager
    def attributes(self, directory):
        c, w = self.c, self.w

        class SecurityAttributes(c.Structure):
            _fields_ = [('size', w.DWORD), ('descriptor', c.c_void_p), ('inherit', w.BOOL)]

        descriptor = c.c_void_p()
        inheritance = 'OICI' if directory else ''
        sddl = f'O:{self.user_text}D:P(A;{inheritance};FA;;;{self.user_text})'
        if not self.convert(sddl, 1, c.byref(descriptor), None):
            raise c.WinError(c.get_last_error())
        try:
            attrs = SecurityAttributes(c.sizeof(SecurityAttributes), descriptor, False)
            yield c.byref(attrs)
        finally:
            self.local_free(descriptor)

    def open(self, path, *, directory=False, private=False, read=False, create=None,
             source=False, exact_name=False):
        c, w = self.c, self.w
        # Data/list access participates in Windows share checks, unlike metadata-only opens.
        access = 0x81 | (0x20000 if private else 0)  # LIST_DIRECTORY or READ_DATA, READ_ATTRIBUTES, READ_CONTROL
        access |= 0x80000000 if read else 0
        access |= 0x40000000 if create is not None else 0
        options = 0x00200000 | (0x02000000 if directory else 0)
        # Source observations deny new writers as well as rename/delete handles.
        handle = self.open_file(str(path), access, 1 if source else 3, create,
                                1 if create is not None else 3, options, None)
        if handle == c.c_void_p(-1).value:
            code = c.get_last_error()
            if code in (2, 3):
                raise FileNotFoundError(str(path))
            if code in (80, 183):
                raise FileExistsError(str(path))
            raise c.WinError(code)
        try:
            tag = (w.DWORD * 2)()
            if (not self.get_attributes(handle, 9, tag, c.sizeof(tag))
                    or tag[0] & 0x440 or bool(tag[0] & 0x10) != directory):
                _fail()  # Reparse and device entries are never used.
            final_name = c.create_unicode_buffer(512)
            count = self.final_name(handle, final_name, len(final_name), 0)
            if (not 0 < count < len(final_name)
                    or final_name.value.casefold() != (r'\\?' + '\\' + str(path)).casefold()):
                _fail('DRIFT')
            if exact_name and Path(final_name.value).name != path.name:
                _fail('DENIED')
            if private:
                self.validate_private(handle, protected=directory)
            return handle
        except BaseException:
            self.close_handle(handle)
            raise

    def identity(self, handle):
        c = self.c

        class FileId(c.Structure):
            _fields_ = [('volume_serial', c.c_uint64), ('identifier', c.c_ubyte * 16)]

        value = FileId()
        if not self.get_attributes(handle, 18, c.byref(value), c.sizeof(value)):
            raise c.WinError(c.get_last_error())
        return (f'{value.volume_serial:016x}', bytes(value.identifier).hex())

    def _file_basic(self, handle):
        c, w = self.c, self.w

        class FileBasic(c.Structure):
            _fields_ = [('creation', c.c_int64), ('access', c.c_int64),
                        ('write', c.c_int64), ('change', c.c_int64), ('attributes', w.DWORD)]

        basic = FileBasic()
        if not self.get_attributes(handle, 0, c.byref(basic), c.sizeof(basic)):
            raise c.WinError(c.get_last_error())
        return basic

    def durable_identity(self, handle):
        creation = self._file_basic(handle).creation
        volume, identifier = (int(value, 16) for value in self.identity(handle))
        if identifier == 0 or creation <= 0:
            _fail('UNAVAILABLE')
        return volume, identifier, creation

    def source_metadata(self, handle):
        c, w = self.c, self.w

        class FileStandard(c.Structure):
            _fields_ = [('allocation', c.c_int64), ('size', c.c_int64), ('links', w.DWORD),
                        ('delete_pending', c.c_ubyte), ('directory', c.c_ubyte)]

        basic, standard = self._file_basic(handle), FileStandard()
        if not self.get_attributes(handle, 1, c.byref(standard), c.sizeof(standard)):
            raise c.WinError(c.get_last_error())
        if basic.attributes & 0x440 or standard.delete_pending:
            _fail()
        return (self.identity(handle), basic.write, basic.change,
                standard.size, standard.links, bool(standard.directory), basic.attributes)

    def directory(self, path, private, *, source=False):
        path = Path(path)
        # Reject UNC, devices, DOS aliases and alternate data streams.
        if (not path.is_absolute() or re.fullmatch(r'[A-Za-z]:\\', path.anchor) is None
                or len(str(path)) > 240):
            _fail()
        for part in path.parts[1:]:
            _windows_component(part)
        fs = self.c.create_unicode_buffer(16)
        if (self.drive_type(path.anchor) != 3 or not self.volume_info(path.anchor, None, 0, None, None, None, fs, len(fs))
                or fs.value != 'NTFS'):
            _fail('UNAVAILABLE')
        handles = []
        current = Path(path.anchor)
        try:
            handles.append(self.open(current, directory=True, private=private and current == path, source=source))
            for part in path.parts[1:]:
                current /= part
                handles.append(self.open(current, directory=True, private=private and current == path, source=source))
            return _WindowsDirectory(self, path, handles)
        except BaseException:
            for handle in reversed(handles):
                self.close_handle(handle)
            raise


class _WindowsDirectory:
    def __init__(self, backend, path, handles):
        self.backend, self.path, self.handles = backend, path, handles

    def close(self):
        for handle in reversed(self.handles):
            self.backend.close_handle(handle)
        self.handles.clear()

    def identity(self):
        return self.backend.identity(self.handles[-1])

    def durable_identity(self):
        return self.backend.durable_identity(self.handles[-1])

    def file_info(self, name):
        path = self.path / _windows_component(name)
        handle = self.backend.open(path, private=True)
        try:
            return os.stat(path, follow_symlinks=False)
        finally:
            self.backend.close_handle(handle)

    def file(self, name, *, create=False):
        import msvcrt

        path = self.path / _windows_component(name)
        if create:
            with self.backend.attributes(False) as attrs:
                handle = self.backend.open(path, private=True, create=attrs)
        else:
            handle = self.backend.open(path, private=True, read=True)
        try:
            return msvcrt.open_osfhandle(handle, os.O_BINARY | (os.O_WRONLY if create else os.O_RDONLY))
        except BaseException:
            self.backend.close_handle(handle)
            raise

    def mkdir(self, name):
        with self.backend.attributes(True) as attrs:
            if not self.backend.create_directory(str(self.path / _windows_component(name)), attrs):
                code = self.backend.c.get_last_error()
                if code == 183:
                    raise FileExistsError(name)
                raise self.backend.c.WinError(code)


def _directory(path, private=False):
    if os.name == 'nt':
        return _windows_backend().directory(path, private)
    if os.name!='posix' or not hasattr(os,'O_NOFOLLOW') or os.open not in os.supports_dir_fd:_fail('UNAVAILABLE')
    path=os.fspath(path)
    if not os.path.isabs(path) or len(path)>2048:_fail()
    fd=os.open('/',os.O_RDONLY|os.O_DIRECTORY)
    try:
        for part in path.split('/')[1:]:
            if part in ('','.','..') or not re.fullmatch(r'[A-Za-z0-9_.-]+',part):_fail()
            child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
            os.close(fd);fd=child
        info=os.fstat(fd)
        if private and (info.st_uid!=os.geteuid() or stat.S_IMODE(info.st_mode)!=0o700):_fail()
        return fd
    except BaseException:
        os.close(fd)
        raise


def _close_directory(directory):
    if os.name == 'nt':
        directory.close()
    else:
        os.close(directory)


def _directory_identity(directory):
    return directory.identity() if os.name == 'nt' else _identity(os.fstat(directory))


def _owned_mkdir(directory, name):
    if os.name == 'nt':
        directory.mkdir(name)
    else:
        os.mkdir(name, 0o700, dir_fd=directory)


def _list_state(directory):
    return os.listdir(directory.path if os.name == 'nt' else directory)


def _state_member(directory, name):
    if os.name == 'nt':
        return directory.file_info(name)
    return os.stat(name, dir_fd=directory, follow_symlinks=False)


def _state_member_exists(directory, name):
    try:
        if os.name == 'nt':
            os.lstat(directory.path / _windows_component(name))
        else:
            os.stat(name, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError:
        return False
    return True


def _private_file(info):
    return (stat.S_ISREG(info.st_mode) and info.st_nlink == 1
            and (os.name == 'nt' or info.st_uid == os.geteuid() and not stat.S_IMODE(info.st_mode) & 0o077))


def _state_file(directory, name, create=False):
    if os.name == 'nt':
        return directory.file(name, create=create)
    flags = os.O_RDWR | os.O_CREAT | os.O_EXCL if create else os.O_RDONLY
    return os.open(name, flags | os.O_NOFOLLOW, 0o600, dir_fd=directory)


@contextmanager
def _directories(*paths):
    handles=[]
    try:
        for path,private in paths:handles.append(_directory(path,private))
        yield handles
    finally:
        for handle in reversed(handles):_close_directory(handle)


def plan(project, root, target, *, actor, policy_digest=None, config_digest=None, must_be_absent=True, build=None):
    """Read-only plan under a trusted host; creates no file and opens no SQLite DB."""
    if type(build) is not SQLiteBuild:_fail('DENIED')
    build.check()
    if any(type(value) is not str or re.fullmatch('sha256:[0-9a-f]{64}',value) is None for value in (policy_digest,config_digest)):_fail('INVALID_INPUT')
    validate_record(project)
    if project['record_type']!='Project' or type(actor) is not str or not 1<=len(actor)<=128:_fail()
    root,target=Path(root),Path(target)
    if not root.is_absolute() or not target.is_absolute() or not re.fullmatch('[A-Za-z0-9_-][A-Za-z0-9_.-]{0,127}',target.name):_fail()
    if target==root or root in target.parents or target in root.parents:_fail()
    rfd=_directory(root);pfd=None
    try:
        pfd=_directory(target.parent,True)
        # lstat must distinguish an absent entry from a broken link.
        if must_be_absent and _state_member_exists(pfd, target.name):
            _fail('CONFLICT')
        return dict(version='1.0',sqlite_build_digest=build.digest,project_digest=identity(project),project_id=project['project_id'],actor=actor,
                    root_identity=list(_directory_identity(rfd)),parent_identity=list(_directory_identity(pfd)),
                    root_binding=identity({'root':str(root),'identity':list(_directory_identity(rfd))}),
                    target_digest=identity(str(target)),policy_digest=policy_digest,config_digest=config_digest,
                    changes=['new private namespace','new schema v1','initial Project revision'])
    finally:
        _close_directory(rfd)
        if pfd is not None:_close_directory(pfd)


def _schema():return (Path(__file__).parent/'001-initial.sql').read_bytes()


def _lock_statement(connection, sql, deadline, *, before_attempt=None):
    """Retry only admission, transaction entry and a blocked COMMIT.

    The scoped connection has its native busy handler disabled. SQLite's
    handler accounts requested sleeps, which can run longer on a loaded host.
    Measure retries against actual monotonic time and never rerun task DML.
    """
    if deadline is None:
        return connection.execute(sql)
    while True:
        if before_attempt is not None:
            before_attempt()
        try:
            return connection.execute(sql)
        except _sqlite().Error as error:
            remaining = deadline - time.monotonic()
            if (getattr(error, 'sqlite_errorcode', 0) & 255) != _sqlite().SQLITE_BUSY or remaining <= 0:
                raise
            time.sleep(min(0.05, remaining))
            if time.monotonic() >= deadline:
                raise


def _configure(connection, writable=False, lock_deadline=None):
    sqlite=_sqlite()
    connection.setlimit(sqlite.SQLITE_LIMIT_LENGTH,2097152)
    connection.setlimit(sqlite.SQLITE_LIMIT_SQL_LENGTH,32768)
    connection.setlimit(sqlite.SQLITE_LIMIT_ATTACHED,0)
    # Python builds without extension loading are already disabled; require the
    # SQLite connection flag when available and verify its actual readback.
    flag=getattr(sqlite,'SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION',None)
    options={row[0] for row in connection.execute('PRAGMA compile_options')}
    if 'OMIT_LOAD_EXTENSION' in options:
        pass  # Verified compiled-out feature; no unsupported db_config call.
    elif flag is not None:
        connection.setconfig(flag,False)
        if connection.getconfig(flag):_fail('UNAVAILABLE')
    elif hasattr(connection,'enable_load_extension'):
        connection.enable_load_extension(False)
    connection.execute('PRAGMA foreign_keys=ON')
    connection.execute('PRAGMA trusted_schema=OFF')
    if writable:
        _lock_statement(connection, 'PRAGMA synchronous=FULL', lock_deadline)
    if connection.execute('PRAGMA foreign_keys').fetchone()!=(1,) or connection.execute('PRAGMA trusted_schema').fetchone()!=(0,):_fail('UNAVAILABLE')
    if writable:
        if _lock_statement(connection, 'PRAGMA synchronous', lock_deadline).fetchone()!=(2,):_fail('UNAVAILABLE')
    def authorize(action,arg1,arg2,*unused):
        if action in (sqlite.SQLITE_ATTACH,sqlite.SQLITE_DETACH) or action==sqlite.SQLITE_FUNCTION and arg2=='load_extension':return sqlite.SQLITE_DENY
        if action==sqlite.SQLITE_PRAGMA:
            name=(arg1 or '').lower()
            if name=='wal_checkpoint' or name=='journal_mode' and arg2 is not None and arg2.lower()!='delete':return sqlite.SQLITE_DENY
        return sqlite.SQLITE_OK
    connection.set_authorizer(authorize)


def _connect(path, mode, *, lock_deadline=None):
    if os.name != 'nt':
        return _connect_owned(path, mode, lock_deadline=lock_deadline)
    pin = _directory(Path(path).parent)
    try:
        return _connect_owned(path, mode, pin, lock_deadline=lock_deadline)
    except BaseException:
        _close_directory(pin)
        raise


def _connect_owned(path, mode, directory_pin=None, *, lock_deadline=None):
    sqlite=_sqlite()
    with _SQLITE_FILES:
        info=os.stat(path,follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1:_fail()
        key=_identity(info)
        _LIVE_INODES[key]=_LIVE_INODES.get(key,0)+1
    class ManagedConnection(sqlite.Connection):
        def cursor(self,*args,**kwargs):
            cursor=super().cursor(*args,**kwargs)
            self._owned_cursors.add(cursor)
            return cursor
        def execute(self,sql,parameters=()):return self.cursor().execute(sql,parameters)
        def executemany(self,sql,parameters):return self.cursor().executemany(sql,parameters)
        def executescript(self,sql):return self.cursor().executescript(sql)
        def close(self):
            with _SQLITE_FILES:
                registered=getattr(self,'_owned_inode',None)
                if registered is None:return
                # Drain every owned statement before close_v2 can become a
                # zombie connection retaining a native file/lock reference.
                for cursor in list(self._owned_cursors):cursor.close()
                super().close()  # SQLite coordinates its own shared descriptors.
                self._owned_inode=None
                _release_inode(registered)
                if directory_pin is not None:
                    _close_directory(directory_pin)
    opened=[]
    def factory(*args,**kwargs):
        connection=ManagedConnection(*args,**kwargs)
        connection._owned_inode=key;connection._owned_cursors=weakref.WeakSet();opened.append(connection)
        return connection
    try:
        timeout = _SQLITE_BUSY_SECONDS if lock_deadline is None else 0.0
        try:con=sqlite.connect(Path(path).as_uri()+'?mode='+mode,uri=True,timeout=timeout,autocommit=True,factory=factory)
        except BaseException:
            if opened:opened[0].close()
            else:_release_inode(key)
            raise
        try:
            _configure(con,mode!='ro',lock_deadline)
            if _lock_statement(con, 'PRAGMA journal_mode', lock_deadline).fetchone()!=('delete',):_fail('UNSUPPORTED')
        except BaseException:con.close();raise
        return con
    except (sqlite.Error,OSError) as error:
        if _lock_conflict(error):_fail('CONFLICT')
        _fail('UNAVAILABLE')


def _lock_conflict(error):
    sqlite = _sqlite()
    return (getattr(error, 'sqlite_errorcode', 0) & 255) in (sqlite.SQLITE_BUSY, sqlite.SQLITE_LOCKED)


def _error(error):
    sqlite=_sqlite()
    if _lock_conflict(error):_fail('CONFLICT')
    if isinstance(error,sqlite.IntegrityError):_fail('CONFLICT')
    _fail('FAILED')


def _validate_db(con, project, binding, *, lock_deadline=None):
    """Validate the actual held snapshot before own DML or an accepted result."""
    if not con.in_transaction:_fail('INCOMPLETE')
    if _lock_statement(con, 'PRAGMA application_id', lock_deadline).fetchone()!=(APPLICATION_ID,):_fail()
    if con.execute('PRAGMA user_version').fetchone()!=(1,):_fail('UNSUPPORTED')
    if con.execute('PRAGMA journal_mode').fetchone()!=('delete',):_fail('UNSUPPORTED')
    actual=con.execute("SELECT type,name,tbl_name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
    # Compare complete schema objects, including constraints, indexes and triggers.
    scratch=_sqlite().connect(':memory:',autocommit=True)
    try:
        scratch.executescript(_schema().decode())
        expected=scratch.execute("SELECT type,name,tbl_name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
    finally:scratch.close()
    if actual!=expected:_fail('DRIFT')
    migration=con.execute('SELECT version,previous_version,migration_digest FROM schema_migrations').fetchall()
    if migration!=[(1,0,identity_bytes(_schema()))]:_fail('DRIFT')
    row=con.execute('SELECT project_id,instance_id,root_binding_digest FROM projects').fetchall()
    if row!=[(project['project_id'],project['origin_instance_id'],binding)]:_fail()
    if con.execute('PRAGMA integrity_check').fetchall()!=[('ok',)] or con.execute('PRAGMA foreign_key_check').fetchall():_fail('DRIFT')
    # No imported historical PASS/eligibility or operation row creates live rights.
    for pid,rid,kind,ver,rev,body,digest in con.execute('SELECT * FROM records'):
        record=strict_json(body.encode());validate_record(record)
        from arexon.evidence import references
        targets={r[0] for r in con.execute('SELECT to_id FROM record_edges WHERE project_id=? AND from_id=? AND from_revision=?',(pid,rid,rev))}
        if not references(record)<=targets:_fail('INCOMPLETE')
        if canonical(record)!=body.encode() or identity(record)!=digest or (pid,rid,kind,ver,rev)!=(record['project_id'],record['record_id'],record['record_type'],record['schema_version'],record['revision']):_fail('DRIFT')
    return True


def identity_bytes(raw):return 'sha256:'+hashlib.sha256(raw).hexdigest()


def append_intent(scope,record,*,expected_revision,expected_generation,fence,operation_id,idempotency_key,edges=(),actor,policy_digest,config_digest):
    """Canonical exact operator scope; computing this digest grants no authority."""
    return identity({'record':record,'edges':[list(e) for e in edges],'generation':expected_generation,
                     'fence':fence,'expected_revision':expected_revision,'operation_id':operation_id,
                     'idempotency_key':idempotency_key,'actor':actor,'policy':policy_digest,
                     'config':config_digest,'scope':identity(scope)})


class ProjectStore:
    """Trusted-host service, not a deserializer. Admission lives only in this object.

    Host must bind the current actor, namespace ownership, local filesystem,
    exclusion of hostile writers, root/config/policy and scope. No grants in DB.
    """
    def __init__(self):_fail()
    def __reduce__(self):raise TypeError('Store admission cannot be serialized')
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()
    def close(self):
        if not self.closed:
            self.closed=True
            _close_directory(self.fd);_close_directory(self.parent_fd)

    @classmethod
    def _admit(cls, operation, target, scope, build):
        operation.check_current()
        if type(build) is not SQLiteBuild:_fail()
        build.check()
        if scope.get('sqlite_build_digest')!=build.digest:_fail('DRIFT')
        if scope['project_digest']!=identity(operation.project) or scope['actor']!=operation.actor:_fail()
        if scope['policy_digest'] not in (None,operation.policy_digest) or scope['config_digest'] not in (None,operation.config_digest):_fail()
        if scope['root_identity']!=list(operation._root_identity or ()):_fail('UNAVAILABLE')
        if scope['root_binding']!=identity({'root':operation._root,'identity':list(operation._root_identity)}):_fail('DRIFT')
        target=Path(target)
        if scope['target_digest']!=identity(str(target)):_fail()
        self=object.__new__(cls);self.closed=True;self.op=operation;self.build=build;self.path=target;self.scope=strict_json(canonical(scope));self.scope_digest=identity(scope)
        self.parent_fd=_directory(target.parent,True)
        try:
            if scope['parent_identity']!=list(_directory_identity(self.parent_fd)):_fail('DRIFT')
            self.fd=_directory(target,True)
        except BaseException:_close_directory(self.parent_fd);raise
        self.ns_identity=_directory_identity(self.fd);self.closed=False
        self.epoch=uuid.uuid4().hex;self.db_identity=None
        return self

    @classmethod
    def create(cls, operation, target, scope, capability, *, build):
        pid=operation.project['project_id'];sd=identity(scope)
        operation.require(capability,'state.create',pid,sd)
        fresh=plan(operation.project,operation._root,target,actor=operation.actor,policy_digest=scope['policy_digest'],config_digest=scope['config_digest'],build=build)
        if fresh!=scope:_fail('DRIFT')
        pfd=_directory(Path(target).parent,True)
        try:_owned_mkdir(pfd, Path(target).name)
        except FileExistsError:_fail('CONFLICT')
        finally:_close_directory(pfd)
        self=cls._admit(operation,target,scope,build)
        try:
            os.close(_state_file(self.fd, 'state.sqlite3', create=True))
            self.db_identity=self._files(new=True)
            con=_connect(self.path/'state.sqlite3','rw')
            try:
                if con.execute('PRAGMA journal_mode=DELETE').fetchone()!=('delete',):_fail('UNAVAILABLE')
                self.writing=True
                con.execute('BEGIN IMMEDIATE')
                try:
                    if con.execute('PRAGMA journal_mode').fetchone()!=('delete',):_fail('UNSUPPORTED')
                    # No executescript: it can implicitly commit a pending transaction.
                    for statement in re.sub(r'--[^\n]*','',_schema().decode()).split(';'):
                        if statement.strip():con.execute(statement)
                    con.execute('PRAGMA application_id=1095915598')
                    con.execute('PRAGMA user_version=1')
                    now=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')
                    con.execute('INSERT INTO schema_migrations VALUES(1,0,?,?)',(identity_bytes(_schema()),now))
                    con.execute('INSERT INTO projects VALUES(?,1,?,?,0,1)',(pid,operation.project['origin_instance_id'],scope['root_binding']))
                    cls._insert(con,operation.project)
                    con.execute('UPDATE projects SET generation=1 WHERE project_id=?',(pid,))
                    operation.require(capability,'state.create',pid,sd);self._files(new=True)
                    con.execute('COMMIT')
                except BaseException:
                    if con.in_transaction:con.execute('ROLLBACK')
                    raise
                con.execute('BEGIN')
                _validate_db(con,operation.project,scope['root_binding'])
                con.execute('COMMIT')
            finally:con.close();self.writing=False
            return self
        except BaseException:
            # Keep unaccepted owned namespace for explicit inspection, never erase
            # an unknown concurrently changed tree on failure.
            self.close();raise

    @classmethod
    def open(cls, operation, target, scope, capability, *, build):
        operation.require(capability,'state.read',operation.project['project_id'],identity(scope))
        self=cls._admit(operation,target,scope,build)
        try:
            self.db_identity=self._files()
            # The connection validates its held snapshot before yielding.
            with self._connection(False,capability):
                pass
            return self
        except BaseException:self.close();raise

    def _files(self,new=False):
        if self.closed:_fail()
        self.op.check_current()
        with _directories((self.path,True),(self.path.parent,True),(self.op._root,False)) as (fresh,parent,root):
            if _directory_identity(root)!=self.op._root_identity:_fail('DRIFT')
            if _directory_identity(fresh)!=self.ns_identity or _directory_identity(parent)!=_directory_identity(self.parent_fd):_fail('DRIFT')
        names=set(_list_state(self.fd))
        if names-{'state.sqlite3','state.sqlite3-journal'}:_fail('DRIFT')
        # A journal is accepted only while our active writer owns the transaction.
        # An abandoned/hot journal is explicit recovery-required, never auto-repaired.
        if 'state.sqlite3-journal' in names and not getattr(self,'writing',False):_fail('INCOMPLETE')
        for name in names:
            info=_state_member(self.fd, name)
            if not _private_file(info):_fail()
        with _SQLITE_FILES:
            info=_state_member(self.fd, 'state.sqlite3')
            if info.st_size>67108864:_fail()
            dbid=_identity(info)
            if self.db_identity is not None and dbid!=self.db_identity:_fail('DRIFT')
            if _LIVE_INODES.get(dbid):
                # Header was admitted before a managed connection opened it.
                # During SQLite lifetime use stat only: no open/dup/close of DB.
                return dbid
            fd=_state_file(self.fd, 'state.sqlite3')
            try:
                info=os.fstat(fd)
                if _identity(info)!=dbid or not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_size>67108864:_fail()
                if not new:
                    data=os.read(fd,100)
                    if len(data)!=100 or data[:16]!=b'SQLite format 3\0':_fail()
                    if data[18:20]!=b'\1\1':_fail('UNSUPPORTED')
                    if int.from_bytes(data[68:72],'big')!=APPLICATION_ID:_fail()
                    if int.from_bytes(data[60:64],'big')!=1:_fail('UNSUPPORTED')
                return dbid
            finally:os.close(fd)

    def _require(self,cap,action):
        if identity(self.scope)!=self.scope_digest:_fail('DRIFT')
        self.op.require(cap,action,self.op.project['project_id'],self.scope_digest)
        self._files()

    @contextmanager
    def _connection(self,write,read_cap=None,write_grant=None):
        self.build.check();self._files()
        lock_deadline = min(self.op._deadline, time.monotonic() + _SQLITE_BUSY_SECONDS)
        con = _connect(self.path/'state.sqlite3','rw' if write else 'ro',lock_deadline=lock_deadline)
        try:
            if write:
                self.writing=True
                _lock_statement(con, 'BEGIN IMMEDIATE', lock_deadline)
            else:
                con.execute('BEGIN')
            # The first metadata read pins the read transaction. Keep this same
            # snapshot/lock from validation through the accepted operation.
            _validate_db(con,self.op.project,self.scope['root_binding'],lock_deadline=lock_deadline)
            yield con
            if write:
                def verify_commit_scope():
                    if read_cap is None:
                        self._files()
                    else:
                        self._require(read_cap,'state.read')
                    if write_grant is not None:
                        self.op.require(*write_grant)

                _lock_statement(con, 'COMMIT', lock_deadline, before_attempt=verify_commit_scope)
            elif read_cap is not None:self._require(read_cap,'state.read')
            else:self.op.check_current()
            if not write:con.execute('COMMIT')
        except _sqlite().Error as error:
            if con.in_transaction:con.execute('ROLLBACK')
            _error(error)
        except BaseException:
            if con.in_transaction:con.execute('ROLLBACK')
            raise
        finally:
            con.close();self.writing=False

    @staticmethod
    def _insert(con,record):
        con.execute('INSERT INTO records VALUES(?,?,?,?,?,?,?)',(record['project_id'],record['record_id'],record['record_type'],record['schema_version'],record['revision'],canonical(record).decode(),identity(record)))

    def inspect(self,cap):
        self._require(cap,'state.read')
        with self._connection(False,cap) as con:
            generation,fence=con.execute('SELECT generation,fence FROM projects').fetchone()
            result=dict(project_id=self.op.project['project_id'],generation=generation,fence=fence,tables=len(TABLES),
                        records=con.execute('SELECT count(*) FROM records').fetchone()[0],journal_mode=con.execute('PRAGMA journal_mode').fetchone()[0],
                        sqlite_version=_sqlite().sqlite_version,sqlite_source_id=con.execute('SELECT sqlite_source_id()').fetchone()[0],
                        compile_options=[r[0] for r in con.execute('PRAGMA compile_options')],foreign_keys=con.execute('PRAGMA foreign_keys').fetchone()[0],trusted_schema=con.execute('PRAGMA trusted_schema').fetchone()[0],synchronous=con.execute('PRAGMA synchronous').fetchone()[0],
                        validation_epoch=self.epoch,historical_eligibility='UNVERIFIED',qualification='PARTIAL')
        return result

    def get(self,cap,record_id,revision=None):
        self._require(cap,'state.read')
        if type(record_id) is not str or re.fullmatch('[a-z]+-[0-9a-f]{32}',record_id) is None:_fail('INVALID_INPUT')
        if revision is not None and (type(revision) is not int or not 1<=revision<=MAX_INT):_fail('INVALID_INPUT')
        with self._connection(False,cap) as con:
            row=con.execute('SELECT body_json FROM records WHERE project_id=? AND record_id=? AND (? IS NULL OR revision=?) ORDER BY revision DESC LIMIT 1',(self.op.project['project_id'],record_id,revision,revision)).fetchone()
            if row is None:_fail('UNAVAILABLE')
            return strict_json(row[0].encode())

    def append(self,cap,record,*,expected_revision,expected_generation,fence,operation_id,idempotency_key,edges=()):
        self.op.check_current();validate_record(record)
        if record['project_id']!=self.op.project['project_id'] or record['schema_version']!='1.0':_fail()
        if any(type(n) is not int or not 0<=n<=MAX_INT for n in (expected_revision,expected_generation,fence)):_fail('INVALID_INPUT')
        if type(operation_id) is not str or re.fullmatch('op-[0-9a-f]{32}',operation_id) is None or type(idempotency_key) is not str or re.fullmatch('[A-Za-z0-9:_.-]{1,128}',idempotency_key) is None:_fail('INVALID_INPUT')
        if type(edges) not in (tuple,list) or len(edges)>1000:_fail('INVALID_INPUT')
        frozen=[]
        for edge in edges:
            if type(edge) not in (tuple,list) or len(edge)!=3:_fail('INVALID_INPUT')
            rid,rev,relation=edge
            if type(rid) is not str or re.fullmatch('[a-z]+-[0-9a-f]{32}',rid) is None or type(rev) is not int or not 1<=rev<=MAX_INT or relation not in RELATIONS:_fail('INVALID_INPUT')
            frozen.append((rid,rev,relation))
        if len(set(frozen))!=len(frozen):_fail('CONFLICT')
        from arexon.evidence import references
        if not references(record)<=set(r[0] for r in frozen):_fail('INCOMPLETE')
        action=append_intent(self.scope,record,expected_revision=expected_revision,expected_generation=expected_generation,fence=fence,operation_id=operation_id,idempotency_key=idempotency_key,edges=frozen,actor=self.op.actor,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest)
        self.op.require(cap,'state.write',operation_id,action)
        pid=record['project_id']
        with self._connection(True,write_grant=(cap,'state.write',operation_id,action)) as con:
            prior=con.execute('SELECT operation_id,action_digest,state,result_record_id,result_revision FROM operations WHERE project_id=? AND idempotency_key=?',(pid,idempotency_key)).fetchone()
            if prior:
                if prior[0]!=operation_id or prior[1]!=action:_fail('CONFLICT')
                if prior[2]!='CONFIRMED':_fail('INCOMPLETE')
                self.op.require(cap,'state.write',operation_id,action);self._files()
                return {'record_id':prior[3],'revision':prior[4],'replayed':True}
            con.execute('INSERT INTO operations VALUES(?,?,?,?,?,?,?,NULL,NULL)',(pid,operation_id,idempotency_key,action,expected_generation,fence,'INTENT'))
            params=dict(project_id=pid,record_id=record['record_id'],record_type=record['record_type'],schema_version='1.0',revision=record['revision'],body_json=canonical(record).decode(),body_digest=identity(record),expected_revision=expected_revision,expected_generation=expected_generation,expected_fence=fence)
            if con.execute((Path(__file__).parent/'append-record.sql').read_text(),params).rowcount!=1:_fail('CONFLICT')
            for rid,rev,relation in frozen:
                con.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',(pid,record['record_id'],record['revision'],rid,rev,relation))
            if con.execute('UPDATE projects SET generation=generation+1 WHERE project_id=? AND generation=? AND fence=?',(pid,expected_generation,fence)).rowcount!=1:_fail('CONFLICT')
            # Only historical derived eligibility changes; nothing is promoted CURRENT.
            con.execute("UPDATE eligibility SET status='STALE' WHERE project_id=? AND (record_id=? OR record_id IN (WITH RECURSIVE affected(id) AS (SELECT ? UNION SELECT e.from_id FROM record_edges e JOIN affected a ON e.to_id=a.id WHERE e.project_id=?) SELECT id FROM affected))",(pid,record['record_id'],record['record_id'],pid))
            from arexon.contracts import header
            audit=header('AuditEvent','aud-')
            audit.update(project_id=pid,operation_id=operation_id,event='OBSERVED',
                         actor={'actor_id':self.op.actor,'role':'USER','assurance':'SELF_DECLARED','evidence_ids':[]},
                         subject_ids=[record['record_id']],previous_event_id=None,payload_digest=identity(record),redaction='METADATA_ONLY')
            validate_record(audit);self._insert(con,audit)
            con.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',(pid,audit['record_id'],1,record['record_id'],record['revision'],'OBSERVES'))
            con.execute("UPDATE operations SET state='CONFIRMED',result_record_id=?,result_revision=? WHERE project_id=? AND operation_id=?",(record['record_id'],record['revision'],pid,operation_id))
            self.op.require(cap,'state.write',operation_id,action);self._files()
        return {'record_id':record['record_id'],'revision':record['revision'],'replayed':False}

    def backup(self,cap,target,target_cap):
        """Metadata-only BP04 backup. No omission of future retained object bytes."""
        self._require(cap,'state.read')
        target=Path(target)
        # A second exact target grant is required, not inferred from source read.
        self.op.require(target_cap,'state.create','backup-'+identity(str(target))[7:],self.scope_digest)
        if target.exists() or target.is_symlink():_fail('CONFLICT')
        parent=_directory(target.parent,True)
        try:
            with self._connection(True,read_cap=cap) as owner:
                if owner.execute('SELECT count(*) FROM artifact_objects').fetchone()[0] or owner.execute("SELECT count(*) FROM operations WHERE state IN ('INTENT','OBSERVED','UNKNOWN')").fetchone()[0]:_fail('INCOMPLETE')
                _owned_mkdir(parent, target.name)
                with _directories((target, True)) as (target_dir,):
                    os.close(_state_file(target_dir, 'state.sqlite3', create=True))
                    with ExitStack() as connections:
                        source=_connect(self.path/'state.sqlite3','ro');connections.callback(source.close)
                        dest=_connect(target/'state.sqlite3','rw');connections.callback(dest.close)
                        deadline=time.monotonic()+2

                        def progress(*args):
                            self._require(cap,'state.read')
                            if time.monotonic()>deadline:_fail('CONFLICT')

                        source.backup(dest,pages=64,progress=progress,sleep=0.01)
                        dest.execute('BEGIN')
                        _validate_db(dest,self.op.project,self.scope['root_binding'])
                        dest.execute('COMMIT')
                    self.op.require(target_cap,'state.create','backup-'+identity(str(target))[7:],self.scope_digest)
                    with _SQLITE_FILES:
                        if _LIVE_INODES.get(_identity(_state_member(target_dir, 'state.sqlite3'))):_fail('CONFLICT')
                        raw = _read_state_file(target_dir, 'state.sqlite3', 67108864)
                    manifest={'format_version':'1.0','project_id':self.op.project['project_id'],'database_digest':identity_bytes(raw),'bytes':len(raw),'objects':[],'scope':'metadata-only; grants and eligibility not activated'}
                    with os.fdopen(_state_file(target_dir, 'backup.json', create=True), 'wb') as stream:
                        stream.write(canonical(manifest));stream.flush();os.fsync(stream.fileno())
                    return manifest
        finally:_close_directory(parent)

    def operation(self,cap,operation_id):
        self._require(cap,'state.read')
        if type(operation_id) is not str or re.fullmatch('op-[0-9a-f]{32}',operation_id) is None:_fail('INVALID_INPUT')
        with self._connection(False,cap) as con:
            row=con.execute('SELECT operation_id,state,result_record_id,result_revision FROM operations WHERE project_id=? AND operation_id=?',(self.op.project['project_id'],operation_id)).fetchone()
            if row is None:_fail('UNAVAILABLE')
            return dict(zip(('operation_id','state','result_record_id','result_revision'),row))


def _read_state_file(directory, name, limit):
    with os.fdopen(_state_file(directory, name), 'rb') as stream:
        handle = stream.fileno()
        info = os.fstat(handle)
        if not _private_file(info) or info.st_size > limit:
            _fail()
        raw = stream.read(limit + 1)
        after = os.fstat(handle)
        stamp = lambda f: (f.st_ino, f.st_size, f.st_mtime_ns, f.st_ctime_ns)
        if len(raw) > limit or stamp(info) != stamp(after):
            _fail('DRIFT')
        return raw


def _backup_bytes_unlocked(target,manifest,project_id):
    """Closed snapshot intake shared by verify and restore, after exact admission."""
    fd=_directory(target,True)
    try:
        if set(_list_state(fd))!={'state.sqlite3','backup.json'}:_fail('DRIFT')
        data={name: _read_state_file(fd, name, limit) for name, limit in
              (('state.sqlite3', 67108864), ('backup.json', 1048576))}
        if type(manifest) is not dict or set(manifest)!={'format_version','project_id','database_digest','bytes','objects','scope'} or strict_json(data['backup.json'])!=manifest:_fail('DRIFT')
        raw=data['state.sqlite3']
        if manifest['format_version']!='1.0' or manifest['project_id']!=project_id or manifest['objects']!=[] or manifest['database_digest']!=identity_bytes(raw) or type(manifest['bytes']) is not int or manifest['bytes']!=len(raw) or manifest['scope']!='metadata-only; grants and eligibility not activated':_fail('DRIFT')
        if len(raw)<100 or raw[:16]!=b'SQLite format 3\0' or raw[18:20]!=b'\1\1' or int.from_bytes(raw[68:72],'big')!=APPLICATION_ID or int.from_bytes(raw[60:64],'big')!=1:_fail('UNSUPPORTED')
        return raw
    finally:_close_directory(fd)


def _backup_bytes(target,manifest,project_id):
    with _SQLITE_FILES:
        fd=_directory(target,True)
        try:
            info=_state_member(fd, 'state.sqlite3')
            if _LIVE_INODES.get(_identity(info)):_fail('CONFLICT')
            return _backup_bytes_unlocked(target,manifest,project_id)
        finally:_close_directory(fd)


def verify_backup(operation,target,manifest,capability,*,build):
    """Explicit host-pinned backup intake, not trust imported from backup.json."""
    build.check();target=Path(target)
    sd=backup_intent(operation,target,manifest)
    operation.require(capability,'state.read','backup-'+identity(str(target))[7:],sd)
    _backup_bytes(target,manifest,operation.project['project_id'])
    con=_connect(target/'state.sqlite3','ro')
    try:
        con.execute('BEGIN')
        _validate_db(con,operation.project,identity({'root':operation._root,'identity':list(operation._root_identity)}))
        if con.execute('SELECT count(*) FROM artifact_objects').fetchone()[0] or con.execute('SELECT count(*) FROM artifact_leases').fetchone()[0]:_fail('INCOMPLETE')
    finally:con.close()
    _backup_bytes(target,manifest,operation.project['project_id'])
    operation.require(capability,'state.read','backup-'+identity(str(target))[7:],sd)
    return True


def restore(operation,backup,manifest,target,scope,create_cap,backup_cap,restore_cap,*,build):
    """Restore only to a new unregistered namespace; no live grants replayed.

    Preserves immutable history and logical project ID. A new instance identity
    and validation epoch must be supplied by a newly admitted host operation.
    Caller first verifies using the historical operation's identity, then invokes
    this method with separate current admission. BP04 exposes no registration.
    """
    # Restoring with the old current instance is explicitly forbidden. Parse only
    # after current actor has separately admitted exact backup digest/namespace.
    build.check()
    restore_digest=restore_intent(scope,backup,manifest)
    operation.require(restore_cap,'state.write','restore-'+operation.project['project_id'],restore_digest)
    operation.require(create_cap,'state.create',operation.project['project_id'],identity(scope))
    operation.require(backup_cap,'state.read','backup-'+identity(str(Path(backup)))[7:],restore_digest)
    backup=Path(backup)
    _backup_bytes(backup,manifest,operation.project['project_id'])
    source=_connect(backup/'state.sqlite3','ro')
    try:
        source.execute('BEGIN')
        old=source.execute('SELECT project_id,instance_id,root_binding_digest FROM projects').fetchone()
        if old is None or old[0]!=operation.project['project_id'] or old[1]==operation.project['origin_instance_id']:_fail()
        previous=dict(operation.project,origin_instance_id=old[1])
        _validate_db(source,previous,scope['root_binding'])
        if source.execute('SELECT count(*) FROM artifact_objects').fetchone()[0] or source.execute('SELECT count(*) FROM artifact_leases').fetchone()[0]:_fail('INCOMPLETE')
        store=ProjectStore.create(operation,target,scope,create_cap,build=build)
        try:
            dest=_connect(store.path/'state.sqlite3','rw')
            try:
                deadline=time.monotonic()+2
                def progress(*args):
                    operation.require(restore_cap,'state.write','restore-'+operation.project['project_id'],restore_digest)
                    operation.require(backup_cap,'state.read','backup-'+identity(str(backup))[7:],restore_digest)
                    operation.require(create_cap,'state.create',operation.project['project_id'],identity(scope))
                    if time.monotonic()>deadline:_fail('CONFLICT')
                source.backup(dest,pages=64,progress=progress,sleep=0.01)
                source.close();source=None
                _backup_bytes(backup,manifest,operation.project['project_id'])
                dest.execute('BEGIN IMMEDIATE')
                try:
                    if dest.execute('PRAGMA journal_mode').fetchone()!=('delete',):_fail('UNSUPPORTED')
                    dest.execute('UPDATE projects SET instance_id=?,fence=fence+1',(operation.project['origin_instance_id'],))
                    dest.execute("UPDATE eligibility SET status='UNVERIFIED',checked_epoch=?",(store.epoch,))
                    dest.execute("UPDATE generations SET state='INVALID'")
                    dest.execute("UPDATE operations SET state='UNKNOWN' WHERE state IN ('INTENT','OBSERVED')")
                    operation.require(create_cap,'state.create',operation.project['project_id'],identity(scope))
                    operation.require(restore_cap,'state.write','restore-'+operation.project['project_id'],restore_digest)
                    operation.require(backup_cap,'state.read','backup-'+identity(str(backup))[7:],restore_digest)
                    dest.execute('COMMIT')
                except BaseException:
                    if dest.in_transaction:dest.execute('ROLLBACK')
                    raise
                dest.execute('BEGIN')
                _validate_db(dest,operation.project,scope['root_binding'])
                dest.execute('COMMIT')
            finally:dest.close()
            return store
        except BaseException:store.close();raise
    finally:
        if source is not None:source.close()


def restore_intent(scope,backup,manifest):
    """Exact restore request digest; no authority by itself."""
    return identity({'target_plan':scope,'backup_path_digest':identity(str(Path(backup))),'manifest':manifest})


def backup_intent(operation,target,manifest):
    """Pure exact backup-read scope, not a read or a grant."""
    return identity({'path_digest':identity(str(Path(target))),'manifest':manifest,'project':identity(operation.project),
                     'actor':operation.actor,'policy':operation.policy_digest,'config':operation.config_digest})
