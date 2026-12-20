"""BP04 actual installed state behavior; owned synthetic local fixtures."""
import copy
from contextlib import closing
import json
import os
from pathlib import Path
import tempfile
import unittest

REPO=Path(__file__).resolve().parents[1]
RECORDS={v['record_type']:v for v in json.loads((REPO/'docs/specification/stage-05/fixtures/valid-records.json').read_text())}
def example(kind):return copy.deepcopy(RECORDS[kind])

def build_witness(test):
    import sqlite3
    from arexon.state import SQLiteBuild
    if sqlite3.sqlite_version_info<(3,51,3):test.skipTest('BLOCKED: SQLite below required3.51.3; no fallback')
    with closing(sqlite3.connect(':memory:',autocommit=True)) as con:
        return SQLiteBuild(con.execute('SELECT sqlite_source_id()').fetchone()[0],[r[0] for r in con.execute('PRAGMA compile_options')])

def create_owned_parent(parent):
    from arexon.state import _directories, _owned_mkdir
    with _directories((parent.parent, False)) as (base,):
        _owned_mkdir(base, parent.name)


class StoreTests(unittest.TestCase):
    def test_create_and_read_private_project_store(self):
        from arexon.state import ProjectStore, plan
        from arexon.policies import TrustedOperation
        from arexon.contracts.validation import identity
        with tempfile.TemporaryDirectory(dir=os.environ['AREXON_TEST_TEMP']) as temp:
            base=Path(temp).resolve();root=base/'source';root.mkdir();parent=base/'owned';create_owned_parent(parent)
            build=build_witness(self)
            project=example('Project');scope=plan(project,root,parent/'state',actor='fixture:operator',policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64,build=build)
            grants=[(action,project['project_id'],identity(scope)) for action in ('state.create','state.read','state.write')]
            with TrustedOperation(project=project,root=root,actor='fixture:operator',grants=grants,host_ceiling=grants,policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64) as op:
                store=ProjectStore.create(op,parent/'state',scope,op.authorize('state.create',project['project_id'],identity(scope)),build=build)
                with store:
                    cap=op.authorize('state.read',project['project_id'],identity(scope))
                    status=store.inspect(cap)
                    self.assertEqual(status['generation'],1)
                    self.assertEqual(status['tables'],9)
                    self.assertEqual(status['journal_mode'],'delete')


import sqlite3
import time
import uuid
from arexon.contracts.validation import ContractError,identity
from arexon.policies import TrustedOperation
from arexon.state import ProjectStore,plan,verify_backup,restore,append_intent,restore_intent,backup_intent

class StateBehavior(unittest.TestCase):
    def setUp(self):
        self.build=build_witness(self)
        self.temp=tempfile.TemporaryDirectory(dir=os.environ['AREXON_TEST_TEMP']);self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name).resolve();self.root=self.base/'source';self.root.mkdir();self.parent=self.base/'owned';create_owned_parent(self.parent)
        self.target=self.parent/'state';self.project=example('Project');self.scope=plan(self.project,self.root,self.target,actor='fixture:operator',policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64,build=self.build);self.sd=identity(self.scope)
        self.grants=[(a,self.project['project_id'],self.sd) for a in ('state.create','state.read','state.write')]
        self.backup=self.parent/'backup';self.grants.append(('state.create','backup-'+identity(str(self.backup))[7:],self.sd))
        self.op=TrustedOperation(project=self.project,root=self.root,actor='fixture:operator',grants=self.grants,host_ceiling=self.grants,policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64,deadline_ms=30000);self.addCleanup(self.op.close)
        self.read=self.op.authorize('state.read',self.project['project_id'],self.sd);self.write=self.op.authorize('state.write',self.project['project_id'],self.sd);self.create=self.op.authorize('state.create',self.project['project_id'],self.sd)
        self.store=ProjectStore.create(self.op,self.target,self.scope,self.create,build=self.build);self.addCleanup(self.store.close)
    def append(self,record=None,**changes):
        if record is None:record=example('Source');record['parent_source_ids']=[]
        rights=changes.pop('rights',False)
        kw=dict(expected_revision=0,expected_generation=1,fence=1,operation_id='op-'+'a'*32,idempotency_key='sample');kw.update(changes)
        key=('state.write',kw['operation_id'],append_intent(self.scope,record,actor=self.op.actor,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest,**kw))
        grants=[('state.read',self.project['project_id'],self.sd),key]
        with TrustedOperation(project=self.project,root=self.root,actor=self.op.actor,grants=grants,host_ceiling=grants,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest,deadline_ms=30000) as op:
            with ProjectStore.open(op,self.target,self.scope,op.authorize(*grants[0]),build=self.build) as store:
                if rights:
                    from arexon.policies.rights import intake
                    return intake(store,op.authorize(*key),record,**kw)
                return store.append(op.authorize(*key),record,**kw)
    def check_backup(self,manifest):
        sd=backup_intent(self.op,self.backup,manifest)
        key=('state.read','backup-'+identity(str(self.backup))[7:],sd)
        with TrustedOperation(project=self.project,root=self.root,actor=self.op.actor,grants=[key],host_ceiling=[key],policy_digest=self.op.policy_digest,config_digest=self.op.config_digest) as op:
            return verify_backup(op,self.backup,manifest,op.authorize(*key),build=self.build)
    def assertCode(self,code,callback):
        with self.assertRaises(ContractError) as caught:callback()
        self.assertEqual(caught.exception.code,code)
    def test_exact_schema_and_project_metadata(self):
        if os.name == 'nt':
            from arexon.state import _directories, _private_file, _state_member
            with _directories((self.target, True)) as (namespace,):
                self.assertTrue(_private_file(_state_member(namespace, 'state.sqlite3')))
        else:
            self.assertEqual((self.target/'state.sqlite3').stat().st_mode&0o777,0o600)
            self.assertEqual(self.target.stat().st_mode&0o777,0o700)
        self.assertEqual((REPO/'src/arexon/state/001-initial.sql').read_bytes(),(REPO/'docs/specification/stage-05/sql/001-initial.sql').read_bytes())
        status=self.store.inspect(self.read);self.assertEqual(status['records'],1);self.assertEqual(status['historical_eligibility'],'UNVERIFIED')
        self.assertEqual(self.store.get(self.read,self.project['record_id']),self.project)
    def test_cas_immutable_revisions_and_generation(self):
        one=example('Source');self.append(one);two=copy.deepcopy(one);two['revision']=2;two['locator']='changed.txt'
        self.append(two,expected_revision=1,expected_generation=2,operation_id='op-'+'b'*32,idempotency_key='revision2')
        self.assertEqual(self.store.get(self.read,one['record_id'],1),one);self.assertEqual(self.store.get(self.read,one['record_id']),two)
        self.assertEqual(self.store.inspect(self.read)['generation'],3)
    def test_stale_cas_fence_and_rollback(self):
        for kw in ({'expected_generation':0},{'expected_revision':1},{'fence':2}):self.assertCode('CONFLICT',lambda kw=kw:self.append(**kw))
        self.assertEqual(self.store.inspect(self.read)['records'],1);self.assertEqual(self.store.inspect(self.read)['generation'],1)
    def test_idempotency_same_scope_and_changed_payload_conflict(self):
        result=self.append();self.assertFalse(result['replayed']);self.assertTrue(self.append()['replayed'])
        self.assertEqual(self.store.operation(self.read,'op-'+'a'*32)['state'],'CONFIRMED')
        record=example('Source');record['locator']='other';self.assertCode('CONFLICT',lambda:self.append(record))
        self.assertEqual(self.store.inspect(self.read)['generation'],2)
    def test_exact_revision_edges_and_missing_reference(self):
        source=example('Source');self.append(source)
        child=example('Artifact')
        self.assertCode('INCOMPLETE',lambda:self.append(child,expected_generation=2,idempotency_key='child',operation_id='op-'+'b'*32))
        self.assertCode('CONFLICT',lambda:self.append(child,expected_generation=2,idempotency_key='child',operation_id='op-'+'b'*32,edges=[(source['record_id'],2,'DERIVED_FROM')]))
        self.append(child,expected_generation=2,idempotency_key='child',operation_id='op-'+'b'*32,edges=[(source['record_id'],1,'DERIVED_FROM')])
        self.assertEqual(self.store.get(self.read,child['record_id']),child)
    def test_cross_project_record_and_capability_rejected(self):
        foreign=example('Source');foreign['project_id']='prj-'+'f'*32;self.assertCode('DENIED',lambda:self.append(foreign))
        with TrustedOperation(project=self.project,root=self.root,actor='fixture:operator',grants=self.grants,host_ceiling=self.grants,policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64) as op:
            alien=op.authorize('state.read',self.project['project_id'],self.sd)
            self.assertCode('DENIED',lambda:self.store.inspect(alien))
    def test_revoked_scope_never_rehydrated(self):
        self.op.revoke();self.assertCode('DENIED',lambda:self.store.inspect(self.read))
    def test_foreign_newer_and_wal_header_refused_before_reopen(self):
        for offset,raw,code in ((68,b'xxxx','DENIED'),(60,(2).to_bytes(4,'big'),'UNSUPPORTED'),(18,b'\2\2','UNSUPPORTED')):
            p=self.target/'state.sqlite3';original=p.read_bytes();changed=bytearray(original);changed[offset:offset+len(raw)]=raw;p.write_bytes(changed)
            self.assertCode(code,lambda:self.store.inspect(self.read));self.assertEqual(p.read_bytes(),changed);p.write_bytes(original)
    def test_schema_tamper_no_migration(self):
        with closing(sqlite3.connect(self.target/'state.sqlite3',autocommit=True)) as con:con.execute('CREATE TABLE intruder(x)')
        original=(self.target/'state.sqlite3').read_bytes();self.assertCode('DRIFT',lambda:self.store.inspect(self.read));self.assertEqual((self.target/'state.sqlite3').read_bytes(),original)
    def test_namespace_swap_and_sidecar_links(self):
        moved=self.parent/'moved'
        if os.name == 'nt':
            with self.assertRaises(PermissionError):
                self.target.rename(moved)
            self.assertFalse(moved.exists())
        else:
            self.target.rename(moved);self.target.mkdir(mode=0o700)
            self.assertCode('DRIFT',lambda:self.store.inspect(self.read));self.target.rmdir();moved.rename(self.target)
        (self.target/'state.sqlite3-journal').symlink_to(self.root/'canary')
        self.assertCode('INCOMPLETE',lambda:self.store.inspect(self.read));self.assertFalse((self.root/'canary').exists())
    def test_database_symlink_and_hardlink_reject(self):
        p=self.target/'state.sqlite3';moved=self.parent/'saved';p.rename(moved);p.symlink_to(moved)
        self.assertCode('DENIED',lambda:self.store.inspect(self.read));p.unlink();moved.rename(p)
        os.link(p,self.parent/'linked');self.assertCode('DENIED',lambda:self.store.inspect(self.read))
    def test_readonly_does_not_change_bytes_or_create_absent(self):
        p=self.target/'state.sqlite3';before=p.read_bytes();self.store.inspect(self.read);self.assertEqual(p.read_bytes(),before)
        self.store.close();p.unlink()
        with self.assertRaises((ContractError,FileNotFoundError)):ProjectStore.open(self.op,self.target,self.scope,self.read,build=self.build)
        self.assertFalse(p.exists())
    def test_busy_bounded_conflict(self):
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        import arexon.state as state

        path = self.target/'state.sqlite3'
        with closing(sqlite3.connect(path,autocommit=True)) as con:
            con.execute('BEGIN IMMEDIATE')
            start=time.monotonic();self.assertCode('CONFLICT',lambda:self.append());self.assertLess(time.monotonic()-start,3.5)
            con.execute('ROLLBACK')

            con.execute('BEGIN EXCLUSIVE')
            start = time.monotonic()
            self.assertCode('CONFLICT', lambda: state._connect(path, 'rw', lock_deadline=start + 0.25))
            self.assertLess(time.monotonic() - start, 1.5)
            start = time.monotonic()
            self.assertCode('CONFLICT', self.append)
            self.assertLess(time.monotonic() - start, 3.5)
            con.execute('ROLLBACK')
        self.assertEqual(self.store.inspect(self.read)['generation'],1)

        busy = sqlite3.OperationalError('database is locked')
        busy.sqlite_errorcode = sqlite3.SQLITE_BUSY
        connection = Mock()
        connection.execute.side_effect = [busy, None]
        clock = SimpleNamespace(monotonic=Mock(side_effect=[0.0, 0.125]), sleep=Mock())
        with patch.object(state, 'time', clock), self.assertRaises(sqlite3.OperationalError):
            state._lock_statement(connection, 'BEGIN IMMEDIATE', 0.1)
        connection.execute.assert_called_once_with('BEGIN IMMEDIATE')
        clock.sleep.assert_called_once_with(0.05)

        with closing(sqlite3.connect(path,autocommit=True)) as reader:
            reader.execute('BEGIN')
            self.assertEqual(reader.execute('SELECT generation FROM projects').fetchone(), (1,))

            def revoke_while_waiting(delay):
                self.op.revoke()
                reader.execute('ROLLBACK')

            sleep = Mock(side_effect=revoke_while_waiting)
            clock = SimpleNamespace(monotonic=time.monotonic, sleep=sleep)
            grant = (self.write, 'state.write', self.project['project_id'], self.sd)
            with patch.object(state, 'time', clock), self.assertRaises(ContractError) as revoked:
                with self.store._connection(True, write_grant=grant) as writer:
                    writer.execute('UPDATE projects SET generation=2')
            self.assertEqual(revoked.exception.code, 'DENIED')
            sleep.assert_called_once()
            self.assertEqual(reader.execute('SELECT generation FROM projects').fetchone(), (1,))
    def test_backup_manifest_and_corruption(self):
        self.append();cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd)
        manifest=self.store.backup(self.read,self.backup,cap);self.assertTrue(self.check_backup(manifest))
        self.assertCode('CONFLICT',lambda:self.store.backup(self.read,self.backup,cap))
        p=self.backup/'state.sqlite3';raw=p.read_bytes();p.write_bytes(raw+b'x');self.assertCode('DRIFT',lambda:self.check_backup(manifest))
    def test_backup_no_target_authority(self):
        self.assertCode('DENIED',lambda:self.store.backup(self.read,self.backup,self.create));self.assertFalse(self.backup.exists())
    def test_rights_metadata_cannot_grant(self):
        from arexon.policies.rights import intake
        self.assertCode('INVALID_INPUT',lambda:intake(self.store,self.write,example('Permission')))
        e=example('Evidence');e['claim_axis']='DECLARED';e['status']='PASS';self.assertCode('DENIED',lambda:intake(self.store,self.write,e))
    def test_optional_sqlite_unavailable_no_files(self):
        import sys
        original=sys.modules['sqlite3'];sys.modules['sqlite3']=None
        try:self.assertCode('UNAVAILABLE',lambda:self.store.inspect(self.read))
        finally:sys.modules['sqlite3']=original
    def test_restore_separate_namespace_new_epoch_no_grants(self):
        self.append();cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd);manifest=self.store.backup(self.read,self.backup,cap)
        project=copy.deepcopy(self.project);project['origin_instance_id']='restored-instance';target=self.parent/'restored';scope=plan(project,self.root,target,actor='fixture:operator',policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64,build=self.build);sd=identity(scope)
        rd=restore_intent(scope,self.backup,manifest)
        grants=[('state.create',project['project_id'],sd),('state.read',project['project_id'],sd),('state.read','backup-'+identity(str(self.backup))[7:],rd),('state.write','restore-'+project['project_id'],rd)]
        with TrustedOperation(project=project,root=self.root,actor='fixture:operator',grants=grants,host_ceiling=grants,policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64,deadline_ms=30000) as op:
            with restore(op,self.backup,manifest,target,scope,op.authorize(*grants[0]),op.authorize(*grants[2]),op.authorize(*grants[3]),build=self.build) as restored:
                self.assertNotEqual(restored.epoch,self.store.epoch)
                self.assertEqual(restored.get(op.authorize(*grants[1]),example('Source')['record_id']),example('Source'))
                self.assertCode('DENIED',lambda:restored.get(self.read,example('Source')['record_id']))
                self.assertEqual(restored.inspect(op.authorize(*grants[1]))['fence'],2)

    def test_project_wide_write_cap_is_not_exact_authority(self):
        self.assertCode('DENIED',lambda:self.store.append(self.write,example('Source'),expected_revision=0,expected_generation=1,fence=1,operation_id='op-'+'a'*32,idempotency_key='sample'))
        self.assertEqual(self.store.inspect(self.read)['generation'],1)

    def test_two_real_stores_remain_independent(self):
        root=self.base/'other-source';root.mkdir();target=self.parent/'other-state';project=example('Project');project['record_id']=project['project_id']='prj-'+'f'*32;project['origin_instance_id']='other-instance'
        scope=plan(project,root,target,actor='fixture:operator',policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64,build=self.build);sd=identity(scope);grants=[(a,project['project_id'],sd) for a in ('state.create','state.read','state.write')]
        with TrustedOperation(project=project,root=root,actor='fixture:operator',grants=grants,host_ceiling=grants,policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64) as op:
            with ProjectStore.create(op,target,scope,op.authorize(*grants[0]),build=self.build) as other:
                self.append()
                self.assertCode('UNAVAILABLE',lambda:other.get(op.authorize(*grants[1]),example('Source')['record_id']))
                self.assertEqual(other.inspect(op.authorize(*grants[1]))['generation'],1)
                self.assertCode('DENIED',lambda:other.inspect(self.read))
    def test_migration_failure_leaves_no_partial_schema(self):
        from unittest.mock import patch
        import arexon.state as state
        target=self.parent/'broken';scope=plan(self.project,self.root,target,actor='fixture:operator',policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64,build=self.build);sd=identity(scope);grants=[('state.create',self.project['project_id'],sd)]
        with TrustedOperation(project=self.project,root=self.root,actor='fixture:operator',grants=grants,host_ceiling=grants,policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64) as op:
            original=state._schema()
            with patch.object(state,'_schema',return_value=original+b';THIS IS NOT SQL;'):
                with self.assertRaises((sqlite3.Error,ContractError)):ProjectStore.create(op,target,scope,op.authorize(*grants[0]),build=self.build)
        with closing(sqlite3.connect(target/'state.sqlite3',autocommit=True)) as con:
            self.assertEqual(con.execute('SELECT name FROM sqlite_schema').fetchall(),[])
            self.assertEqual(con.execute('PRAGMA application_id').fetchone(),(0,))
            self.assertEqual(con.execute('PRAGMA user_version').fetchone(),(0,))
    def test_attach_and_extension_loading_disabled(self):
        with self.store._connection(False) as con:
            self.assertEqual(con.getlimit(sqlite3.SQLITE_LIMIT_ATTACHED),0)
            with self.assertRaises(sqlite3.DatabaseError):con.execute('ATTACH DATABASE ? AS untrusted',(':memory:',))
            with self.assertRaises(sqlite3.DatabaseError):con.execute('SELECT load_extension(?)',('fixture-not-a-library',))
    def test_rights_decision_and_evidence_remain_claims(self):
        from arexon.policies.rights import intake
        source=example('Source');self.append(source)
        artifact=example('Artifact');self.append(artifact,expected_generation=2,idempotency_key='artifact',operation_id='op-'+'b'*32,edges=[(source['record_id'],1,'DERIVED_FROM')])
        task=example('Task');self.append(task,expected_generation=3,idempotency_key='task',operation_id='op-'+'c'*32,edges=[(source['record_id'],1,'REQUIRES'),(artifact['record_id'],1,'REQUIRES')])
        evidence=example('Evidence');out=self.append(evidence,rights=True,expected_revision=0,expected_generation=4,fence=1,operation_id='op-'+'d'*32,idempotency_key='evidence',edges=[(task['record_id'],1,'OBSERVES'),(source['record_id'],1,'OBSERVES')]);self.assertEqual(out['grants_created'],0);self.assertEqual(out['rights_status'],'UNVERIFIED')
        decision=example('DecisionRecord');decision['evidence_ids']=[evidence['record_id']]
        out=self.append(decision,rights=True,expected_revision=0,expected_generation=5,fence=1,operation_id='op-'+'e'*32,idempotency_key='rights-decision',edges=[(task['record_id'],1,'REQUIRES'),(evidence['record_id'],1,'REQUIRES')]);self.assertEqual(out['rights_status'],'UNVERIFIED');self.assertEqual(self.store.get(self.read,decision['record_id']),decision)
    def test_backup_cancellation_unaccepted_and_unknown_effect_refused(self):
        with self.store._connection(True) as con:
            con.execute('INSERT INTO operations VALUES(?,?,?,?,?,?,?,NULL,NULL)',(self.project['project_id'],'op-'+'a'*32,'unknown','sha256:'+'1'*64,1,1,'UNKNOWN'))
        cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd)
        self.assertCode('INCOMPLETE',lambda:self.store.backup(self.read,self.backup,cap));self.assertFalse(self.backup.exists())
    def test_schema_level_wrong_project_edges_reject(self):
        with self.assertRaises(ContractError):
            with self.store._connection(True) as con:
                con.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',('prj-'+'f'*32,self.project['record_id'],1,self.project['record_id'],1,'REQUIRES'))
        self.assertEqual(self.store.inspect(self.read)['generation'],1)

    def test_build_floor_and_unadmitted_build_before_namespace(self):
        from arexon.state import SQLiteBuild
        from unittest.mock import patch
        with patch.object(sqlite3,'sqlite_version_info',(3,51,2)):
            self.assertCode('UNAVAILABLE',lambda:plan(self.project,self.root,self.parent/'old',actor='fixture:operator',policy_digest=self.op.policy_digest,config_digest=self.op.config_digest,build=self.build))
        self.assertFalse((self.parent/'old').exists())
        self.assertCode('DRIFT',lambda:SQLiteBuild('unadmitted-source',[]))
    def test_read_revocation_after_query_rejects_result(self):
        from contextlib import contextmanager
        from unittest.mock import patch
        original=self.store._connection
        @contextmanager
        def revoke_after_query(*args,**kwargs):
            with original(*args,**kwargs) as con:
                yield con
                self.op.revoke()
        with patch.object(self.store,'_connection',revoke_after_query):
            self.assertCode('DENIED',lambda:self.store.get(self.read,self.project['record_id']))
    def test_read_namespace_drift_after_query_rejects_result(self):
        from contextlib import contextmanager
        from unittest.mock import patch
        original=self.store._connection
        @contextmanager
        def drift_after_query(*args,**kwargs):
            with original(*args,**kwargs) as con:
                yield con
                self.target.rename(self.parent/'moved');self.target.mkdir(mode=0o700)
        with patch.object(self.store,'_connection',drift_after_query):
            if os.name == 'nt':
                with self.assertRaises(PermissionError):
                    self.store.get(self.read,self.project['record_id'])
                self.assertFalse((self.parent/'moved').exists())
            else:
                self.assertCode('DRIFT',lambda:self.store.get(self.read,self.project['record_id']))
    def test_operation_envelope_refs_require_exact_edges(self):
        record=example('OperationEnvelope');record['project_id']=self.project['project_id'];record['record_refs']=[self.project['record_id']]
        record['records']=[];record['page']=None;record['next_cursor']=None;record['data_digest']=identity({'records':[],'page':None,'next_cursor':None})
        self.assertCode('INCOMPLETE',lambda:self.append(record))
        self.append(record,edges=[(self.project['record_id'],1,'OBSERVES')])
    def test_backup_verification_no_grant_and_changed_manifest_reject(self):
        cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd);manifest=self.store.backup(self.read,self.backup,cap)
        self.assertCode('DENIED',lambda:verify_backup(self.op,self.backup,manifest,self.read,build=self.build))
        changed=dict(manifest,database_digest='sha256:'+'f'*64);sd=backup_intent(self.op,self.backup,manifest);key=('state.read','backup-'+identity(str(self.backup))[7:],sd)
        with TrustedOperation(project=self.project,root=self.root,actor=self.op.actor,grants=[key],host_ceiling=[key],policy_digest=self.op.policy_digest,config_digest=self.op.config_digest) as op:
            self.assertCode('DENIED',lambda:verify_backup(op,self.backup,changed,op.authorize(*key),build=self.build))
            token=op.authorize(*key);op.revoke();self.assertCode('DENIED',lambda:verify_backup(op,self.backup,manifest,token,build=self.build))
    def test_cancel_during_backup_never_publishes_manifest(self):
        from unittest.mock import patch
        cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd);original=self.op.require;reads=[]
        def cancel(capability,action,resource,scope):
            if action=='state.read':
                reads.append(action)
                if len(reads)==2:self.op.cancel()
            return original(capability,action,resource,scope)
        with patch.object(self.op,'require',cancel):self.assertCode('DENIED',lambda:self.store.backup(self.read,self.backup,cap))
        self.assertEqual(len(reads),2);self.assertFalse((self.backup/'backup.json').exists())
    def test_process_crash_leaves_recovery_required_not_implicit_repair(self):
        import subprocess,sys
        cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd);manifest=self.store.backup(self.read,self.backup,cap)
        code="import sqlite3,sys,os;c=sqlite3.connect(sys.argv[1],autocommit=True);c.execute('BEGIN IMMEDIATE');c.execute('UPDATE projects SET generation=generation+1');os._exit(23)"
        child=subprocess.run([sys.executable,'-I','-S','-c',code,str(self.target/'state.sqlite3')],capture_output=True,timeout=10)
        self.assertEqual(child.returncode,23);self.assertTrue((self.target/'state.sqlite3-journal').exists());self.assertCode('INCOMPLETE',lambda:self.store.inspect(self.read))
        self.assertTrue(self.check_backup(manifest))

    def test_exact_write_token_for_a_rejects_payload_b(self):
        a=example('Source');kw=dict(expected_revision=0,expected_generation=1,fence=1,operation_id='op-'+'a'*32,idempotency_key='sample')
        digest=append_intent(self.scope,a,actor=self.op.actor,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest,**kw)
        keys=[('state.read',self.project['project_id'],self.sd),('state.write',kw['operation_id'],digest)]
        with TrustedOperation(project=self.project,root=self.root,actor=self.op.actor,grants=keys,host_ceiling=keys,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest) as op:
            with ProjectStore.open(op,self.target,self.scope,op.authorize(*keys[0]),build=self.build) as store:
                b=dict(a,locator='changed.txt');self.assertCode('DENIED',lambda:store.append(op.authorize(*keys[1]),b,**kw))
                self.assertEqual(store.inspect(op.authorize(*keys[0]))['generation'],1)
    def test_opaque_ids_do_not_become_record_dependencies(self):
        from arexon.evidence import references
        value={'root_id':'src-'+'a'*32,'origin_instance_id':'prj-'+'b'*32,'parent_operation_id':'op-'+'c'*32,'actor':{'actor_id':'aud-'+'d'*32},'source_event_id':'evi-'+'e'*32}
        self.assertEqual(references(value),set());self.assertEqual(references({'record_refs':['op-'+'f'*32]}),{'op-'+'f'*32})
    def test_restore_substitution_and_retained_objects_block(self):
        cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd);manifest=self.store.backup(self.read,self.backup,cap)
        project=dict(self.project,origin_instance_id='restore-negative');target=self.parent/'restore-negative';scope=plan(project,self.root,target,actor=self.op.actor,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest,build=self.build)
        rd=restore_intent(scope,self.backup,manifest);keys=[('state.create',project['project_id'],identity(scope)),('state.read','backup-'+identity(str(self.backup))[7:],rd),('state.write','restore-'+project['project_id'],rd)]
        with TrustedOperation(project=project,root=self.root,actor=self.op.actor,grants=keys,host_ceiling=keys,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest) as op:
            changed=dict(manifest,bytes=manifest['bytes']+1)
            self.assertCode('DENIED',lambda:restore(op,self.backup,changed,target,scope,op.authorize(*keys[0]),op.authorize(*keys[1]),op.authorize(*keys[2]),build=self.build));self.assertFalse(target.exists())
        with closing(sqlite3.connect(self.backup/'state.sqlite3',autocommit=True)) as con:con.execute('INSERT INTO artifact_objects VALUES(?,?,?,?)',(project['project_id'],'sha256:'+'1'*64,1,'PUBLISHED'))
        raw=(self.backup/'state.sqlite3').read_bytes();import hashlib
        changed=dict(manifest,database_digest='sha256:'+hashlib.sha256(raw).hexdigest(),bytes=len(raw));(self.backup/'backup.json').write_bytes(json.dumps(changed,sort_keys=True,separators=(',',':')).encode())
        rd=restore_intent(scope,self.backup,changed);keys=[('state.create',project['project_id'],identity(scope)),('state.read','backup-'+identity(str(self.backup))[7:],rd),('state.write','restore-'+project['project_id'],rd)]
        with TrustedOperation(project=project,root=self.root,actor=self.op.actor,grants=keys,host_ceiling=keys,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest) as op:
            self.assertCode('INCOMPLETE',lambda:restore(op,self.backup,changed,target,scope,op.authorize(*keys[0]),op.authorize(*keys[1]),op.authorize(*keys[2]),build=self.build));self.assertFalse(target.exists())

    def test_create_rechecks_mode_after_writer_lock_before_DDL(self):
        from unittest.mock import patch
        import subprocess,sys
        import arexon.state as state
        target=self.parent/'mode-switch-create';scope=plan(self.project,self.root,target,actor=self.op.actor,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest,build=self.build)
        key=('state.create',self.project['project_id'],identity(scope));switched=[];dml=[];original=state._connect
        code="import sqlite3,sys;c=sqlite3.connect(sys.argv[1],autocommit=True);assert c.execute('PRAGMA journal_mode=WAL').fetchone()==('wal',);c.close()"
        def connect(path,mode):
            con=original(path,mode)
            if Path(path).parent!=target:return con
            con.set_trace_callback(lambda sql:dml.append(sql) if sql.lstrip().upper().startswith(('CREATE ','INSERT ','UPDATE ','DELETE ')) else None)
            class BeforeBegin:
                def __getattr__(self,name):return getattr(con,name)
                def execute(self,sql,*args):
                    if sql=='BEGIN IMMEDIATE' and not switched:
                        child=subprocess.run([sys.executable,'-I','-S','-c',code,str(path)],capture_output=True,timeout=10);switched.append(child.returncode)
                    return con.execute(sql,*args)
            return BeforeBegin()
        with TrustedOperation(project=self.project,root=self.root,actor=self.op.actor,grants=[key],host_ceiling=[key],policy_digest=self.op.policy_digest,config_digest=self.op.config_digest) as op:
            with patch.object(state,'_connect',connect):
                with self.assertRaises(ContractError) as caught:ProjectStore.create(op,target,scope,op.authorize(*key),build=self.build)
        self.assertEqual(switched,[0]);self.assertEqual(dml,[],'Own DDL ran after foreign WAL transition')
        self.assertEqual(caught.exception.code,'UNSUPPORTED')

    def test_create_backup_verify_restore_validate_held_snapshots(self):
        from unittest.mock import patch
        import subprocess,sys
        import arexon.state as state
        original=state._validate_db;seen=[]
        code="import sqlite3,sys;c=sqlite3.connect(sys.argv[1],timeout=0.1,autocommit=True)\ntry:r=c.execute('PRAGMA journal_mode=WAL').fetchone();sys.exit(0 if r==('wal',) else 7)\nexcept sqlite3.OperationalError as e:sys.exit(5 if e.sqlite_errorcode&255==sqlite3.SQLITE_BUSY else 7)\nfinally:c.close()"
        def validate(con,*args,**options):
            self.assertTrue(con.in_transaction,'Schema validation has no transaction')
            result=original(con,*args,**options)
            path=con.execute('PRAGMA database_list').fetchone()[2]
            child=subprocess.run([sys.executable,'-I','-S','-c',code,path],capture_output=True,timeout=10)
            self.assertEqual(child.returncode,5,'Validation released its snapshot')
            seen.append(Path(path).parent.name)
            return result
        cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd)
        project=dict(self.project,origin_instance_id='snapshot-restore');target=self.parent/'snapshot-restore'
        scope=plan(project,self.root,target,actor=self.op.actor,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest,build=self.build)
        with patch.object(state,'_validate_db',validate):
            manifest=self.store.backup(self.read,self.backup,cap);self.check_backup(manifest)
            rd=restore_intent(scope,self.backup,manifest);keys=[('state.create',project['project_id'],identity(scope)),('state.read','backup-'+identity(str(self.backup))[7:],rd),('state.write','restore-'+project['project_id'],rd)]
            with TrustedOperation(project=project,root=self.root,actor=self.op.actor,grants=keys,host_ceiling=keys,policy_digest=self.op.policy_digest,config_digest=self.op.config_digest,deadline_ms=30000) as op:
                with restore(op,self.backup,manifest,target,scope,op.authorize(*keys[0]),op.authorize(*keys[1]),op.authorize(*keys[2]),build=self.build):pass
        self.assertIn('backup',seen);self.assertIn('snapshot-restore',seen);self.assertIn('state',seen)

    def test_validated_transaction_blocks_external_journal_switch(self):
        from unittest.mock import patch
        import subprocess,sys
        import arexon.state as state
        original=state._validate_db;observed=[]
        code="import sqlite3,sys;c=sqlite3.connect(sys.argv[1],timeout=0.1,autocommit=True)\ntry:r=c.execute('PRAGMA journal_mode=WAL').fetchone();sys.exit(0 if r==('wal',) else 7)\nexcept sqlite3.OperationalError as e:sys.exit(5 if e.sqlite_errorcode&255==sqlite3.SQLITE_BUSY else 7)\nfinally:c.close()"
        def validate(con,*args,**options):
            value=original(con,*args,**options)
            child=subprocess.run([sys.executable,'-I','-S','-c',code,str(self.target/'state.sqlite3')],capture_output=True,timeout=10)
            observed.append(child.returncode)
            self.assertEqual(child.returncode,5,'Journal mode changed after validation; snapshot not held')
            return value
        with patch.object(state,'_validate_db',validate):
            for write in (False,True):
                with self.store._connection(write):pass
        self.assertEqual(observed,[5,5])

    def test_owned_connection_denies_journal_policy_changes(self):
        import arexon.state as state
        con=state._connect(self.target/'state.sqlite3','rw')
        try:
            for mode in ('WAL','OFF','MEMORY','TRUNCATE','PERSIST'):
                with self.assertRaises(sqlite3.DatabaseError) as caught:con.execute('PRAGMA journal_mode='+mode)
                self.assertEqual(caught.exception.sqlite_errorcode,sqlite3.SQLITE_AUTH)
            with self.assertRaises(sqlite3.DatabaseError):con.execute('PRAGMA wal_checkpoint')
            self.assertEqual(con.execute('PRAGMA journal_mode').fetchone(),('delete',))
        finally:con.close()

    def test_external_idle_WAL_change_is_refused_before_product_read(self):
        import subprocess,sys
        code="import sqlite3,sys;c=sqlite3.connect(sys.argv[1],autocommit=True);assert c.execute('PRAGMA journal_mode=WAL').fetchone()==('wal',);c.close()"
        child=subprocess.run([sys.executable,'-I','-S','-c',code,str(self.target/'state.sqlite3')],capture_output=True,timeout=10)
        self.assertEqual(child.returncode,0)
        path=self.target/'state.sqlite3';before=path.read_bytes()
        self.assertCode('UNSUPPORTED',lambda:self.store.inspect(self.read))
        self.assertEqual(path.read_bytes(),before)

    def test_backup_hash_refuses_a_live_target_connection(self):
        from unittest.mock import patch
        import arexon.state as state
        baseline=dict(state._LIVE_INODES);retained=[];calls=[];original=self.op.require
        def open_completed_target(capability,action,resource,scope):
            value=original(capability,action,resource,scope)
            if action=='state.create' and resource.startswith('backup-'):
                calls.append(action)
                if len(calls)==2:retained.append(state._connect(self.backup/'state.sqlite3','ro'))
            return value
        cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd)
        try:
            with patch.object(self.op,'require',open_completed_target):
                self.assertCode('CONFLICT',lambda:self.store.backup(self.read,self.backup,cap))
            self.assertEqual(len(retained),1)
            self.assertFalse((self.backup/'backup.json').exists())
        finally:
            for con in retained:con.close()
        self.assertEqual(state._LIVE_INODES,baseline)

    def test_managed_close_drains_cursor_and_is_idempotent(self):
        import arexon.state as state
        baseline=dict(state._LIVE_INODES)
        con=state._connect(self.target/'state.sqlite3','ro')
        cursor=con.execute('SELECT project_id FROM projects')
        con.close();con.close()
        self.assertEqual(state._LIVE_INODES,baseline)
        with self.assertRaises(sqlite3.ProgrammingError):cursor.fetchone()

    def test_backup_destination_open_failure_closes_source(self):
        from unittest.mock import patch
        import arexon.state as state
        baseline=dict(state._LIVE_INODES)
        original=state._connect
        def fail_destination(path,mode,**options):
            if Path(path)==self.backup/'state.sqlite3':raise ContractError('UNAVAILABLE')
            return original(path,mode,**options)
        cap=self.op.authorize('state.create','backup-'+identity(str(self.backup))[7:],self.sd)
        with patch.object(state,'_connect',fail_destination):
            self.assertCode('UNAVAILABLE',lambda:self.store.backup(self.read,self.backup,cap))
        self.assertEqual(state._LIVE_INODES,baseline,'Failed backup leaked a native connection registration')
        self.assertFalse((self.backup/'backup.json').exists())

    def test_no_raw_database_reopen_while_sqlite_connection_is_live(self):
        import sys
        active=[False]
        def audit(event,args):
            if active[0] and event=='open' and args[0] in ('state.sqlite3',str(self.target/'state.sqlite3')):
                raise AssertionError('Raw DB descriptor open/close during SQLite lifetime')
        sys.addaudithook(audit)
        with self.store._connection(True):
            active[0]=True
            try:self.store._files()
            finally:active[0]=False

    def test_competing_process_remains_blocked_after_identity_check(self):
        import subprocess,sys
        code="import sqlite3,sys;c=sqlite3.connect(sys.argv[1],timeout=0.1,autocommit=True)\ntry:c.execute('BEGIN IMMEDIATE');c.execute('ROLLBACK');sys.exit(0)\nexcept sqlite3.OperationalError as e:sys.exit(5 if e.sqlite_errorcode&255==sqlite3.SQLITE_BUSY else 7)\nfinally:c.close()"
        with self.store._connection(True):
            self.store._files()
            child=subprocess.run([sys.executable,'-I','-S','-c',code,str(self.target/'state.sqlite3')],capture_output=True,timeout=10)
            self.assertEqual(child.returncode,5,'Another process acquired the live writer lock')

    def test_source_root_swap_rejects_old_scope(self):
        if os.name == 'nt':
            with self.assertRaises(PermissionError):
                self.root.rename(self.base/'old-source')
            self.assertFalse((self.base/'old-source').exists())
        else:
            self.root.rename(self.base/'old-source');self.root.mkdir()
            self.assertCode('DRIFT',lambda:self.store.inspect(self.read))

    def test_skill_dependency_requires_exact_record_edge(self):
        source=example('Source');self.append(source)
        artifact=example('Artifact');self.append(artifact,expected_generation=2,idempotency_key='artifact',operation_id='op-'+'b'*32,edges=[(source['record_id'],1,'DERIVED_FROM')])
        extension=example('Extension');self.append(extension,expected_generation=3,idempotency_key='extension',operation_id='op-'+'c'*32,edges=[(artifact['record_id'],1,'REQUIRES'),(source['record_id'],1,'REQUIRES')])
        skill=example('Skill');skill['dependencies']=[];edges=[(extension['record_id'],1,'REQUIRES'),(source['record_id'],1,'REQUIRES')]
        self.append(skill,expected_generation=4,idempotency_key='base-skill',operation_id='op-'+'d'*32,edges=edges)
        dependent=dict(skill,record_id='skl-'+'f'*32,dependencies=[skill['record_id']])
        kw=dict(expected_generation=5,idempotency_key='dependent',operation_id='op-'+'e'*32)
        self.assertCode('INCOMPLETE',lambda:self.append(dependent,edges=edges,**kw))
        self.append(dependent,edges=edges+[(skill['record_id'],1,'REQUIRES')],**kw)
        self.assertEqual(self.store.get(self.read,dependent['record_id']),dependent)

@unittest.skipUnless(os.name=='nt','N/A: Windows-specific backend denial')
class WindowsState(unittest.TestCase):
    def test_no_path_fallback(self):
        from arexon.state import _directory
        for path in (r'\\server\share\owned', r'\\.\C:\owned',
                     r'C:\owned:stream', r'C:\owned\NUL'):
            with self.subTest(path=path), self.assertRaises(ContractError):
                _directory(Path(path), True)

        import subprocess
        from arexon.state import _directories, _directory_identity, _owned_mkdir

        with tempfile.TemporaryDirectory(dir=os.environ['AREXON_TEST_TEMP']) as temporary:
            base = Path(temporary).resolve()
            project_root = base / 'project'
            project_root.mkdir()
            private = base / 'private'
            broad = base / 'broad'
            with _directories((base, False)) as (parent,):
                _owned_mkdir(parent, private.name)
                _owned_mkdir(parent, broad.name)
            subprocess.run(
                ['icacls', str(broad), '/grant', '*S-1-1-0:(OI)(CI)RX'],
                check=True, capture_output=True, timeout=10)
            with self.assertRaises(ContractError):
                _directory(broad, True)

            alias = base / 'junction'
            subprocess.run(
                [os.environ['COMSPEC'], '/d', '/c', 'mklink', '/J', str(alias), str(private)],
                check=True, capture_output=True, timeout=10)
            with self.assertRaises(ContractError):
                _directory(alias, True)
            alias.rmdir()

            project = example('Project')
            state = ('state.read', project['project_id'], 'sha256:' + '3' * 64)
            source = ('source.read', 'example.txt', 'sha256:' + '4' * 64)
            with TrustedOperation(project=project, root=project_root, actor='fixture:operator',
                                  grants=(state, source), host_ceiling=(state, source),
                                  policy_digest='sha256:' + '1' * 64,
                                  config_digest='sha256:' + '2' * 64) as op:
                op.require(op.authorize(*state), *state)
                self.assertEqual(_directory_identity(op._windows_root), op._root_identity)
                with self.assertRaises(ContractError) as caught:
                    op.require(op.authorize(*source), *source)
                self.assertEqual(caught.exception.code, 'UNAVAILABLE')


class InstalledCLI(unittest.TestCase):
    setUp=StateBehavior.setUp
    assertCode=StateBehavior.assertCode
    def test_two_process_preview_apply_and_inspection(self):
        import subprocess,sys
        bootstrap=os.environ.get('AREXON_TEST_BOOTSTRAP')
        if not bootstrap:self.skipTest('Installed package operator test must use qualified test runner')
        target=self.parent/'cli-state'
        argv=[sys.executable,'-I','-S',str(REPO/'tools/project.py'),'--app',str(Path(bootstrap).parent),'--root',str(self.root),'--state-dir',str(target),'--admit-owned-namespace','--','--format','json']
        raw=json.dumps(self.project).encode()
        p=subprocess.run(argv+['init','plan','--input','-'],input=raw,capture_output=True,timeout=30)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr);preview=json.loads(p.stdout);validate_record=__import__('arexon.contracts.validation',fromlist=['validate_record']).validate_record;validate_record(preview)
        sd=preview['records'][1]['scope_digest'];self.assertFalse(target.exists())
        second=subprocess.run(argv+['init','plan','--input','-'],input=raw,capture_output=True,timeout=30);self.assertEqual(json.loads(second.stdout)['records'][1]['scope_digest'],sd)
        wrong=subprocess.run(argv+['init','apply','--expected-plan','sha256:'+'f'*64,'--input','-'],input=raw,capture_output=True,timeout=30);self.assertEqual(wrong.returncode,5);self.assertFalse(target.exists())
        applied=subprocess.run(argv+['init','apply','--expected-plan',sd,'--input','-'],input=raw,capture_output=True,timeout=30);self.assertEqual(applied.returncode,0,applied.stdout);value=json.loads(applied.stdout);validate_record(value);self.assertEqual(value['state_observation']['generation'],1)
        original=(target/'state.sqlite3').read_bytes()
        for command in ('doctor','status'):
            r=subprocess.run(argv+[command,'project','--input','-'],input=raw,capture_output=True,timeout=30);self.assertEqual(r.returncode,0,r.stdout);validate_record(json.loads(r.stdout));self.assertEqual((target/'state.sqlite3').read_bytes(),original)
        collision=subprocess.run(argv+['init','apply','--expected-plan',sd,'--input','-'],input=raw,capture_output=True,timeout=30);self.assertEqual(collision.returncode,5)
        plain=subprocess.run([sys.executable,'-I','-S',bootstrap,'--format','json','doctor','project','--input','-'],input=raw,capture_output=True,timeout=30);self.assertEqual(plain.returncode,3)

    def test_actual_task_decision_intake(self):
        import subprocess,sys
        if not os.environ.get('AREXON_TEST_BOOTSTRAP'):self.skipTest('Installed package operator test must use qualified test runner')
        from arexon.cli.project import ACTOR,POLICY,CONFIG
        source=example('Source');StateBehavior.append(self,source)
        artifact=example('Artifact');StateBehavior.append(self,artifact,expected_generation=2,idempotency_key='artifact',operation_id='op-'+'b'*32,edges=[(source['record_id'],1,'DERIVED_FROM')])
        task=example('Task');StateBehavior.append(self,task,expected_generation=3,idempotency_key='task',operation_id='op-'+'c'*32,edges=[(source['record_id'],1,'REQUIRES'),(artifact['record_id'],1,'REQUIRES')])
        scope=plan(self.project,self.root,self.target,actor=ACTOR,policy_digest=POLICY,config_digest=CONFIG,build=self.build,must_be_absent=False)
        decision=example('DecisionRecord');request=dict(project=self.project,decision=decision,expected_revision=0,expected_generation=4,fence=1,operation_id='op-'+'d'*32,idempotency_key='decision',edges=[[task['record_id'],1,'REQUIRES']])
        argv=[sys.executable,'-I','-S',str(REPO/'tools/project.py'),'--app',str(Path(os.environ['AREXON_TEST_BOOTSTRAP']).parent),'--root',str(self.root),'--state-dir',str(self.target),'--admit-owned-namespace','--','--format','json','task','decision','--expected-plan',identity(scope),'--input','-']
        malformed=dict(request,decision=[]);before=(self.target/'state.sqlite3').read_bytes()
        rejected=subprocess.run(argv,input=json.dumps(malformed).encode(),capture_output=True,timeout=30);self.assertEqual(rejected.returncode,2);self.assertEqual((self.target/'state.sqlite3').read_bytes(),before)
        result=subprocess.run(argv,input=json.dumps(request).encode(),capture_output=True,timeout=30);self.assertEqual(result.returncode,0,result.stdout+result.stderr);self.assertEqual(json.loads(result.stdout)['state_observation']['generation'],5);self.assertEqual(self.store.get(self.read,decision['record_id']),decision)

    def test_cancel_after_commit_reports_unknown_effect(self):
        import io,sys
        from unittest.mock import patch
        if not os.environ.get('AREXON_TEST_BOOTSTRAP'):self.skipTest('Installed package operator test must use qualified test runner')
        from arexon.cli import main
        from arexon.cli.project import ProjectHost,ACTOR,POLICY,CONFIG
        target=self.parent/'cancel-state';scope=plan(self.project,self.root,target,actor=ACTOR,policy_digest=POLICY,config_digest=CONFIG,build=self.build)
        output=io.BytesIO();stdout=io.TextIOWrapper(output,encoding='utf-8');stdin=io.TextIOWrapper(io.BytesIO(json.dumps(self.project).encode()),encoding='utf-8')
        with patch.object(sys,'stdin',stdin),patch.object(sys,'stdout',stdout),patch.object(ProjectStore,'inspect',side_effect=KeyboardInterrupt):
            code=main(['--format','json','init','apply','--expected-plan',identity(scope),'--input','-'],project_host=ProjectHost(self.root,target,self.build))
        stdout.flush();value=json.loads(output.getvalue());self.assertEqual(code,130);self.assertIn('inspect project effects',value['diagnostics'][0]['message']);self.assertNotIn('no project state was changed',value['diagnostics'][0]['message'])
        with closing(sqlite3.connect(target/'state.sqlite3',autocommit=True)) as con:self.assertEqual(con.execute('SELECT generation FROM projects').fetchone(),(1,))

if __name__=='__main__':unittest.main()
