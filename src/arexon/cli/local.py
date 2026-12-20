"""SM-01 trusted local composition; not a sandbox or executable extension host."""
from contextlib import closing
from pathlib import Path
from arexon.cli.prepared import HybridCLIHost
from arexon.cli.semantic import SelectionSession
from arexon.contracts.validation import canonical,identity,strict_json,validate_record,ContractError
from arexon.evidence import references
from arexon.policies import TrustedOperation,portable_path
from arexon.readers.snapshot import read_file
from arexon.state import SQLiteBuild,ProjectStore,plan,append_intent

ACTOR='operator:trusted-local'
POLICY=identity({'profile':'trusted-local-macos-v1','code':'trusted-own-only'})
CONFIG=identity({'resources':'explicit-root-and-exact-source-paths','state':'metadata-only'})


def _need(value,code='DENIED'):
    if not value:raise ContractError(code)


class LocalWorkflow:
    """Host API: constructor resources are supplied by the reviewed operator.

    Inert metadata/proposals cannot widen source_paths or execute an agent. The
    effective platform sandbox remains in force. No hostile same-user guarantee.
    """
    def __init__(self,root,target,project,contracts,packet,stages,*,source_paths,decision_scope):
        validate_record(project);_need(project['record_type']=='Project','INVALID_INPUT')
        self.root=Path(root);self.target=Path(target)
        _need(self.root.is_absolute() and self.target.is_absolute(),'INVALID_INPUT')
        self.project=strict_json(canonical(project));self.packet=strict_json(canonical(packet))
        _need(type(source_paths) in (list,tuple) and len(source_paths)<=1000,'INVALID_INPUT')
        for path in source_paths:portable_path(path)
        self._source_paths=frozenset(source_paths)
        self.session=SelectionSession(contracts,self.packet,stages,agent_policy='SCOPE_BASED',
            decision_scope=decision_scope,allowed_actions=('metadata.read','source.read'))
        _need(self.packet['task']['project_id']==project['project_id'])
        self._adapter=None;self._prepared_host=None;self._receipt=None;self._source_records=[];self._storage='NOT_RUN'

    def __reduce__(self):raise TypeError('Local operators are not persisted authority')

    def catalog(self,**options):return self.session.catalog_page(**options)

    def _read_sources(self):
        grants=[]
        for source in self._source_records:
            _need(source['locator'] in self._source_paths)
            grants.append(('source.read',source['locator'],identity(source)))
        result={};total=0
        with TrustedOperation(project=self.project,root=self.root,actor=ACTOR,grants=grants,host_ceiling=grants,
                policy_digest=POLICY,config_digest=CONFIG,deadline_ms=30000) as op:
            for source,key in zip(self._source_records,grants):
                raw=read_file(op,op.authorize(*key),source);total+=len(raw)
                _need(total<=16*1024*1024,'INCOMPLETE');result[source['record_id']]=raw
        return result

    def prepare(self,proposal):
        self._invalidate()
        selection=self.session.propose(proposal)
        _need(selection['status']=='READY_FOR_PREPARATION','INCOMPLETE')
        selected={k for stage in selection['stage_selection'] for k in stage['instruction_source_ids']}
        known={s['record_id']:s for s in self.packet['catalog']['sources']}
        _need(selected<=set(known),'INCOMPLETE')
        self._source_records=[known[k] for k in sorted(selected)]
        sources=self._read_sources()
        host,receipt=self.session.prepare(sources)
        self._adapter=HybridCLIHost(self.session,self.packet,receipt);self._prepared_host=host;self._receipt=receipt
        return strict_json(canonical(receipt))

    def _invalidate(self):
        previous=self._prepared_host
        self._adapter=None;self._prepared_host=None;self._receipt=None;self._source_records=[]
        if previous is not None:previous.replace_sources({})

    def _current(self):
        _need(self._adapter is not None,'UNAVAILABLE')
        try:
            _need(self.session.current_host() is self._prepared_host,'DRIFT')
            meta=self._prepared_host.client_metadata()
            _need(meta['plan_digest']==self._receipt['context_plan_digest'] and meta['scope_key']==self._receipt['scope_key'],'DRIFT')
            self._read_sources()
        except BaseException:
            self._invalidate();raise

    def run(self,arguments,stream):
        self._current()
        return self._adapter.run(arguments,stream)

    def performance_report(self):return self.session.current_host().performance_report()

    def observations(self):
        if self._adapter is not None:
            try:_need(self.session.current_host() is self._prepared_host,'DRIFT')
            except ContractError:self._invalidate()
        return dict(profile='trusted-local-macos-v1',source_acquisition='FILE_SAME_HANDLE_VERIFIED' if self._adapter is not None else 'NOT_CURRENT',
            verified_source_ids=[s['record_id'] for s in self._source_records],storage=self._storage,
            client_delivery='UNKNOWN',instruction_use='NOT_CHECKED',platform_controls='UNCHANGED',
            authority='EXACT_OPERATION_ONLY',semantic_qualification='PARTIAL')

    def persist_task(self):
        """Explicit host action only. Persist inert Source/Artifact/Task metadata.

        Each append uses current generation/fence and exact intent capability.
        No task completion, imported grant or source content is stored. Partial
        progress remains inspectable; repeated identical records are preserved.
        """
        self._current()
        import sqlite3
        with closing(sqlite3.connect(':memory:',autocommit=True)) as con:
            build=SQLiteBuild(con.execute('SELECT sqlite_source_id()').fetchone()[0],[r[0] for r in con.execute('PRAGMA compile_options')])
        self._storage='METADATA_INCOMPLETE'  # May leave confirmed partial metadata on failure.
        new=not self.target.exists()
        scope=plan(self.project,self.root,self.target,actor=ACTOR,policy_digest=POLICY,config_digest=CONFIG,must_be_absent=new,build=build)
        sd=identity(scope);read_key=('state.read',self.project['project_id'],sd)
        grants=[read_key]+([('state.create',self.project['project_id'],sd)] if new else [])
        with TrustedOperation(project=self.project,root=self.root,actor=ACTOR,grants=grants,host_ceiling=grants,
                policy_digest=POLICY,config_digest=CONFIG,deadline_ms=30000) as op:
            cap=op.authorize(*read_key)
            store=ProjectStore.create(op,self.target,scope,op.authorize(*grants[-1]),build=build) if new else ProjectStore.open(op,self.target,scope,cap,build=build)
            with store:
                pending={r['record_id']:r for r in self.packet['subjects']+[self.packet['task']]}
                done={self.project['record_id']};revisions={self.project['record_id']:self.project['revision']}
                while pending:
                    available=[k for k,r in pending.items() if references(r)<=done]
                    _need(bool(available),'INCOMPLETE')
                    for key in sorted(available):
                        record=pending.pop(key)
                        try:old=store.get(cap,key)
                        except ContractError as error:
                            if error.code!='UNAVAILABLE':raise
                            old=None
                        if old is not None:
                            _need(old==record,'CONFLICT')
                        else:
                            current=store.inspect(cap)
                            edges=[(k,revisions[k],'REQUIRES') for k in sorted(references(record))]
                            token=identity(record)[7:]
                            kwargs=dict(expected_revision=0,expected_generation=current['generation'],fence=current['fence'],
                                operation_id='op-'+token[:32],idempotency_key='local-'+token,edges=edges)
                            intent=append_intent(scope,record,actor=ACTOR,policy_digest=POLICY,config_digest=CONFIG,**kwargs)
                            write=('state.write',kwargs['operation_id'],intent)
                            with TrustedOperation(project=self.project,root=self.root,actor=ACTOR,grants=[read_key,write],host_ceiling=[read_key,write],
                                    policy_digest=POLICY,config_digest=CONFIG,deadline_ms=30000) as writer:
                                with ProjectStore.open(writer,self.target,scope,writer.authorize(*read_key),build=build) as destination:
                                    destination.append(writer.authorize(*write),record,**kwargs)
                        done.add(key);revisions[key]=record['revision']
                self._storage='METADATA_CONFIRMED'
                return store.inspect(cap)
