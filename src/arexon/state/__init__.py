"""C06 owned SQLite metadata store. External trusted host admission is mandatory.

SQLite reopens canonical paths: the operator must exclude hostile same-user/native
writers to the private namespace and its ancestors. This is not a custom safe VFS.
Windows and network filesystems have not been qualified. No arbitrary DB imports.
"""
from contextlib import contextmanager, ExitStack
from datetime import datetime, timezone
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


def _directory(path, private=False):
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


@contextmanager
def _directories(*paths):
    handles=[]
    try:
        for path,private in paths:handles.append(_directory(path,private))
        yield handles
    finally:
        for handle in reversed(handles):os.close(handle)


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
        if must_be_absent:
            try:os.stat(target.name,dir_fd=pfd,follow_symlinks=False)
            except FileNotFoundError:pass
            else:_fail('CONFLICT')
        return dict(version='1.0',sqlite_build_digest=build.digest,project_digest=identity(project),project_id=project['project_id'],actor=actor,
                    root_identity=list(_identity(os.fstat(rfd))),parent_identity=list(_identity(os.fstat(pfd))),
                    root_binding=identity({'root':str(root),'identity':list(_identity(os.fstat(rfd)))}),
                    target_digest=identity(str(target)),policy_digest=policy_digest,config_digest=config_digest,
                    changes=['new private namespace','new schema v1','initial Project revision'])
    finally:
        os.close(rfd)
        if pfd is not None:os.close(pfd)


def _schema():return (Path(__file__).parent/'001-initial.sql').read_bytes()


def _configure(connection, writable=False):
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
    if writable:connection.execute('PRAGMA synchronous=FULL')
    if connection.execute('PRAGMA foreign_keys').fetchone()!=(1,) or connection.execute('PRAGMA trusted_schema').fetchone()!=(0,):_fail('UNAVAILABLE')
    if writable and connection.execute('PRAGMA synchronous').fetchone()!=(2,):_fail('UNAVAILABLE')
    def authorize(action,arg1,arg2,*unused):
        if action in (sqlite.SQLITE_ATTACH,sqlite.SQLITE_DETACH) or action==sqlite.SQLITE_FUNCTION and arg2=='load_extension':return sqlite.SQLITE_DENY
        if action==sqlite.SQLITE_PRAGMA:
            name=(arg1 or '').lower()
            if name=='wal_checkpoint' or name=='journal_mode' and arg2 is not None and arg2.lower()!='delete':return sqlite.SQLITE_DENY
        return sqlite.SQLITE_OK
    connection.set_authorizer(authorize)


def _connect(path, mode):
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
                if registered is not None:
                    self._owned_inode=None
                    _release_inode(registered)
    opened=[]
    def factory(*args,**kwargs):
        connection=ManagedConnection(*args,**kwargs)
        connection._owned_inode=key;connection._owned_cursors=weakref.WeakSet();opened.append(connection)
        return connection
    try:
        try:con=sqlite.connect(Path(path).as_uri()+'?mode='+mode,uri=True,timeout=2.0,autocommit=True,factory=factory)
        except BaseException:
            if opened:opened[0].close()
            else:_release_inode(key)
            raise
        try:
            _configure(con,mode!='ro')
            if con.execute('PRAGMA journal_mode').fetchone()!=('delete',):_fail('UNSUPPORTED')
        except BaseException:con.close();raise
        return con
    except (sqlite.Error,OSError):_fail('UNAVAILABLE')


def _error(error):
    sqlite=_sqlite()
    primary=getattr(error,'sqlite_errorcode',0)&255
    if primary in (sqlite.SQLITE_BUSY,sqlite.SQLITE_LOCKED):_fail('CONFLICT')
    if isinstance(error,sqlite.IntegrityError):_fail('CONFLICT')
    _fail('FAILED')


def _validate_db(con, project, binding):
    """Validate the actual held snapshot before own DML or an accepted result."""
    if not con.in_transaction:_fail('INCOMPLETE')
    if con.execute('PRAGMA application_id').fetchone()!=(APPLICATION_ID,):_fail()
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
            os.close(self.fd);os.close(self.parent_fd)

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
            if scope['parent_identity']!=list(_identity(os.fstat(self.parent_fd))):_fail('DRIFT')
            self.fd=_directory(target,True)
        except BaseException:os.close(self.parent_fd);raise
        self.ns_identity=_identity(os.fstat(self.fd));self.closed=False
        self.epoch=uuid.uuid4().hex;self.db_identity=None
        return self

    @classmethod
    def create(cls, operation, target, scope, capability, *, build):
        pid=operation.project['project_id'];sd=identity(scope)
        operation.require(capability,'state.create',pid,sd)
        fresh=plan(operation.project,operation._root,target,actor=operation.actor,policy_digest=scope['policy_digest'],config_digest=scope['config_digest'],build=build)
        if fresh!=scope:_fail('DRIFT')
        pfd=_directory(Path(target).parent,True)
        try:os.mkdir(Path(target).name,0o700,dir_fd=pfd)
        except FileExistsError:_fail('CONFLICT')
        finally:os.close(pfd)
        self=cls._admit(operation,target,scope,build)
        try:
            fd=os.open('state.sqlite3',os.O_CREAT|os.O_EXCL|os.O_RDWR|os.O_NOFOLLOW,0o600,dir_fd=self.fd);os.close(fd)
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
            with self._connection(False,capability) as con:_validate_db(con,operation.project,scope['root_binding'])
            return self
        except BaseException:self.close();raise

    def _files(self,new=False):
        if self.closed:_fail()
        self.op.check_current()
        with _directories((self.path,True),(self.path.parent,True),(self.op._root,False)) as (fresh,parent,root):
            if _identity(os.fstat(root))!=self.op._root_identity:_fail('DRIFT')
            if _identity(os.fstat(fresh))!=self.ns_identity or _identity(os.fstat(parent))!=_identity(os.fstat(self.parent_fd)):_fail('DRIFT')
        names=set(os.listdir(self.fd))
        if names-{'state.sqlite3','state.sqlite3-journal'}:_fail('DRIFT')
        # A journal is accepted only while our active writer owns the transaction.
        # An abandoned/hot journal is explicit recovery-required, never auto-repaired.
        if 'state.sqlite3-journal' in names and not getattr(self,'writing',False):_fail('INCOMPLETE')
        for name in names:
            info=os.stat(name,dir_fd=self.fd,follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_uid!=os.geteuid() or stat.S_IMODE(info.st_mode)&0o077:_fail()
        with _SQLITE_FILES:
            info=os.stat('state.sqlite3',dir_fd=self.fd,follow_symlinks=False)
            if info.st_size>67108864:_fail()
            dbid=_identity(info)
            if self.db_identity is not None and dbid!=self.db_identity:_fail('DRIFT')
            if _LIVE_INODES.get(dbid):
                # Header was admitted before a managed connection opened it.
                # During SQLite lifetime use stat only: no open/dup/close of DB.
                return dbid
            fd=os.open('state.sqlite3',os.O_RDONLY|os.O_NOFOLLOW,dir_fd=self.fd)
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
        con=_connect(self.path/'state.sqlite3','rw' if write else 'ro')
        try:
            if write:self.writing=True
            con.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
            # The first metadata read pins the read transaction. Keep this same
            # snapshot/lock from validation through the accepted operation.
            _validate_db(con,self.op.project,self.scope['root_binding'])
            yield con
            if write:
                self._files();self.op.check_current()
                if write_grant is not None:self.op.require(*write_grant)
                if read_cap is not None:self._require(read_cap,'state.read')
                con.execute('COMMIT')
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
                os.mkdir(target.name,0o700,dir_fd=parent)
                target_fd=_directory(target,True)
                try:
                    fd=os.open('state.sqlite3',os.O_CREAT|os.O_EXCL|os.O_RDWR|os.O_NOFOLLOW,0o600,dir_fd=target_fd);os.close(fd)
                finally:os.close(target_fd)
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
                    if _LIVE_INODES.get(_identity(os.stat(target/'state.sqlite3',follow_symlinks=False))):_fail('CONFLICT')
                    raw=(target/'state.sqlite3').read_bytes()
                manifest={'format_version':'1.0','project_id':self.op.project['project_id'],'database_digest':identity_bytes(raw),'bytes':len(raw),'objects':[],'scope':'metadata-only; grants and eligibility not activated'}
                mfd=os.open(str(target/'backup.json'),os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
                try:
                    with os.fdopen(os.dup(mfd),'wb') as stream:stream.write(canonical(manifest));stream.flush();os.fsync(stream.fileno())
                finally:os.close(mfd)
                return manifest
        finally:os.close(parent)

    def operation(self,cap,operation_id):
        self._require(cap,'state.read')
        if type(operation_id) is not str or re.fullmatch('op-[0-9a-f]{32}',operation_id) is None:_fail('INVALID_INPUT')
        with self._connection(False,cap) as con:
            row=con.execute('SELECT operation_id,state,result_record_id,result_revision FROM operations WHERE project_id=? AND operation_id=?',(self.op.project['project_id'],operation_id)).fetchone()
            if row is None:_fail('UNAVAILABLE')
            return dict(zip(('operation_id','state','result_record_id','result_revision'),row))


def _backup_bytes_unlocked(target,manifest,project_id):
    """Closed snapshot intake shared by verify and restore, after exact admission."""
    fd=_directory(target,True)
    try:
        if set(os.listdir(fd))!={'state.sqlite3','backup.json'}:_fail('DRIFT')
        data={}
        for name,limit in (('state.sqlite3',67108864),('backup.json',1048576)):
            handle=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
            try:
                info=os.fstat(handle)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_uid!=os.geteuid() or stat.S_IMODE(info.st_mode)&0o077 or info.st_size>limit:_fail()
                with os.fdopen(os.dup(handle),'rb') as stream:data[name]=stream.read(limit+1)
                after=os.fstat(handle)
                if (info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns)!=(after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns):_fail('DRIFT')
            finally:os.close(handle)
        if type(manifest) is not dict or set(manifest)!={'format_version','project_id','database_digest','bytes','objects','scope'} or strict_json(data['backup.json'])!=manifest:_fail('DRIFT')
        raw=data['state.sqlite3']
        if manifest['format_version']!='1.0' or manifest['project_id']!=project_id or manifest['objects']!=[] or manifest['database_digest']!=identity_bytes(raw) or type(manifest['bytes']) is not int or manifest['bytes']!=len(raw) or manifest['scope']!='metadata-only; grants and eligibility not activated':_fail('DRIFT')
        if len(raw)<100 or raw[:16]!=b'SQLite format 3\0' or raw[18:20]!=b'\1\1' or int.from_bytes(raw[68:72],'big')!=APPLICATION_ID or int.from_bytes(raw[60:64],'big')!=1:_fail('UNSUPPORTED')
        return raw
    finally:os.close(fd)


def _backup_bytes(target,manifest,project_id):
    with _SQLITE_FILES:
        fd=_directory(target,True)
        try:
            info=os.stat('state.sqlite3',dir_fd=fd,follow_symlinks=False)
            if _LIVE_INODES.get(_identity(info)):_fail('CONFLICT')
            return _backup_bytes_unlocked(target,manifest,project_id)
        finally:os.close(fd)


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
