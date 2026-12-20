"""Trusted local C06 metadata recovery composition, not a second state backend.

The host supplies an explicit project/root/state namespace. No imported JSON
creates permissions; live exact-operation grants are minted only by this host.
Snapshots retain metadata only. Retained objects, external effects and whole-client
resume remain outside this admitted backend. Restore never activates registration.
"""
from contextlib import closing
from copy import deepcopy
from pathlib import Path
import uuid
from arexon.contracts.validation import validate_record,identity,ContractError
from arexon.policies import TrustedOperation
from arexon.state import ProjectStore,SQLiteBuild,plan,verify_backup,restore,backup_intent,restore_intent
from arexon.cli.local import ACTOR,POLICY,CONFIG


def current_sqlite_build():
    import sqlite3
    with closing(sqlite3.connect(':memory:',autocommit=True)) as con:
        return SQLiteBuild(con.execute('SELECT sqlite_source_id()').fetchone()[0],[r[0] for r in con.execute('PRAGMA compile_options')])


class ProjectRecovery:
    """Explicit host-owned namespace; standard platform permissions stay in force."""
    def __init__(self,root,state,project):
        validate_record(project)
        if project['record_type']!='Project':raise ContractError()
        self.root=Path(root).absolute();self.state=Path(state).absolute();self.project=deepcopy(project)

    def __reduce__(self):raise TypeError('Recovery hosts are not serialized authority')

    def _plan(self,*,new=False,project=None,target=None):
        build=current_sqlite_build();project=self.project if project is None else project;target=self.state if target is None else Path(target).absolute()
        scope=plan(project,self.root,target,actor=ACTOR,policy_digest=POLICY,config_digest=CONFIG,must_be_absent=new,build=build)
        return build,scope

    def _operation(self,keys,project=None):
        return TrustedOperation(project=self.project if project is None else project,root=self.root,actor=ACTOR,grants=keys,host_ceiling=keys,policy_digest=POLICY,config_digest=CONFIG,deadline_ms=30000)

    def initialize(self):
        build,scope=self._plan(new=True);sd=identity(scope);keys=[(a,self.project['project_id'],sd) for a in ('state.create','state.read')]
        with self._operation(keys) as op:
            with ProjectStore.create(op,self.state,scope,op.authorize(*keys[0]),build=build) as store:return store.inspect(op.authorize(*keys[1]))

    def inspect(self):
        build,scope=self._plan();key=('state.read',self.project['project_id'],identity(scope))
        try:
            with self._operation([key]) as op:
                with ProjectStore.open(op,self.state,scope,op.authorize(*key),build=build) as store:return store.inspect(op.authorize(*key))
        except FileNotFoundError:raise ContractError('UNAVAILABLE') from None

    def checkpoint(self,destination):
        destination=Path(destination).absolute();build,scope=self._plan();sd=identity(scope)
        read=('state.read',self.project['project_id'],sd);create=('state.create','backup-'+identity(str(destination))[7:],sd)
        with self._operation([read,create]) as op:
            with ProjectStore.open(op,self.state,scope,op.authorize(*read),build=build) as store:manifest=store.backup(op.authorize(*read),destination,op.authorize(*create))
        self.verify_snapshot(destination,manifest)
        return manifest

    def verify_snapshot(self,destination,manifest):
        destination=Path(destination).absolute();build=current_sqlite_build()
        # Compute pure intent first; data itself is not a grant. This explicit
        # reviewed host admits exactly the caller-requested snapshot for intake.
        with self._operation([]) as draft:sd=backup_intent(draft,destination,manifest)
        key=('state.read','backup-'+identity(str(destination))[7:],sd)
        with self._operation([key]) as op:return verify_backup(op,destination,manifest,op.authorize(*key),build=build)

    def read_manifest(self,snapshot):
        """Read only the explicit snapshot's bounded original manifest via C02."""
        from arexon.readers.snapshot import _read
        from arexon.state import _directories, _read_state_file
        import os
        from arexon.contracts.validation import strict_json
        snapshot=Path(snapshot).absolute()
        sd=identity({'purpose':'snapshot-manifest','project_id':self.project['project_id'],'snapshot':str(snapshot)})
        action = 'state.read' if os.name == 'nt' else 'source.read'
        key=(action,'backup.json',sd)
        with TrustedOperation(project=self.project,root=snapshot,actor=ACTOR,grants=[key],host_ceiling=[key],policy_digest=POLICY,config_digest=CONFIG,deadline_ms=30000) as op:
            op.require(op.authorize(*key),*key)
            with _directories((snapshot, True)) as (directory,):
                raw = _read_state_file(directory, 'backup.json', 4096) if os.name == 'nt' else _read(op,('backup.json',),4096)
        manifest=strict_json(raw)
        if type(manifest) is not dict or set(manifest)!={'format_version','project_id','database_digest','bytes','objects','scope'} or manifest.get('project_id')!=self.project['project_id']:raise ContractError('DENIED')
        return manifest

    def restore_snapshot(self,snapshot,manifest,destination):
        snapshot=Path(snapshot).absolute();destination=Path(destination).absolute();self.verify_snapshot(snapshot,manifest)
        fresh=deepcopy(self.project);fresh['origin_instance_id']='instance-'+uuid.uuid4().hex
        build,scope=self._plan(new=True,project=fresh,target=destination);sd=identity(scope);intent=restore_intent(scope,snapshot,manifest)
        keys=[('state.create',fresh['project_id'],sd),('state.read','backup-'+identity(str(snapshot))[7:],intent),('state.write','restore-'+fresh['project_id'],intent),('state.read',fresh['project_id'],sd)]
        with self._operation(keys,project=fresh) as op:
            with restore(op,snapshot,manifest,destination,scope,*(op.authorize(*k) for k in keys[:3]),build=build) as store:status=store.inspect(op.authorize(*keys[3]))
        return dict(project=fresh,state=status,activation='UNREGISTERED',grants_restored=False,external_effects='NOT_RECONCILED',scope='OWNED_METADATA_ONLY')

    def operation_status(self,operation_id):
        build,scope=self._plan();key=('state.read',self.project['project_id'],identity(scope))
        try:
            with self._operation([key]) as op:
                with ProjectStore.open(op,self.state,scope,op.authorize(*key),build=build) as store:result=store.operation(op.authorize(*key),operation_id)
        except ContractError as error:
            if error.code!='UNAVAILABLE':raise
            return dict(status='UNAVAILABLE',external_replay='NOT_AUTHORIZED')
        return dict(status='OBSERVED_HISTORICAL_METADATA',operation=result,external_replay='NOT_AUTHORIZED')
