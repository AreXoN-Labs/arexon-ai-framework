"""Cooperative model proposals over pinned metadata, never a model API or grant.

The host supplies proposals from its current model. This module owns only the
closed data boundary and reuses C04 closure and C08 original-page preparation.
Recognizing all semantic requirements remains fallible and independently tested.
"""
import io
import re

from arexon.contracts.validation import ContractError,canonical,strict_json,identity
from arexon.extensions.metadata import _validated_catalog,_bundle_from_validated
from arexon.workflows.task import prepare_task
from arexon.workflows.matching import _code_data,selection_identity

PROTOCOL_VERSION='host-proposal-1.2-scope-coverage'


def _need(value,code='INVALID_INPUT'):
    if not value:raise ContractError(code)


def _copy(value):return strict_json(canonical(value))


def _ids(values,known):
    _need(type(values) is list and len(values)<=1000 and all(type(v) is str for v in values))
    _need(len(values)==len(set(values)),'CONFLICT')
    _need(set(values)<=known,'INCOMPLETE')
    return set(values)


def _text(value,limit):
    _need(type(value) is str and 0<len(value)<=limit and bool(value.strip()))


def semantic_identity():
    functions=(_need,_copy,_ids,_text,SelectionSession.__init__,SelectionSession.catalog_page,SelectionSession.catalog_details,
        SelectionSession.propose,SelectionSession._propose,SelectionSession._agent_needs,SelectionSession._skill_needs,
        SelectionSession._required_guidance,SelectionSession.decision_record,
        SelectionSession.prepare,SelectionSession._live,SelectionSession.current_host,
        _bundle_from_validated,_validated_catalog,prepare_task)
    return identity(dict(protocol=PROTOCOL_VERSION,rule_engine=selection_identity(),
        code=[_code_data(f.__code__) for f in functions]))


class SelectionSession:
    """One host-owned metadata/task snapshot and at most eight additive rounds.

    Metadata descriptions and model reasons are untrusted data. No executable,
    provider, filesystem, native permission or delivery observation is acquired.
    External retained previews are historical; current access rechecks identities.
    """
    def __init__(self,contracts,packet,stages,*,summaries=(),allowed_actions=('metadata.read',),
                 required_skill_ids=(),required_agent_ids=(),required_source_ids=(),agent_policy='LEGACY',decision_scope=None):
        _need(agent_policy in ('LEGACY','NEED_BASED','SCOPE_BASED'))
        if decision_scope is not None:_text(decision_scope,256)
        self._agent_policy=agent_policy;self._decision_scope=decision_scope
        self._packet=_copy(packet);self._contracts=contracts
        p=self._packet
        _need(type(p) is dict and set(p)=={'format_version','task','acceptance','subjects','catalog','requirements','instructions','context_seed','context_id'})
        _need(p['format_version']=='2.0','UNSUPPORTED')
        prepare_task(p['task'],p['acceptance'],p['subjects'],contracts=contracts)
        self._project=p['task']['project_id']
        self._catalog,_=_validated_catalog(p['catalog'],contracts=contracts,project_id=self._project)
        for values in self._catalog.values():values.sort(key=lambda r:r['record_id'])
        self._skills={r['record_id']:r for r in self._catalog['skills']}
        self._agents={r['record_id']:r for r in self._catalog['agents']}
        self._sources={r['record_id'] for r in self._catalog['sources']}
        req=p['requirements']
        _need(type(req) is dict and set(req)=={'format_version','skill_ids','agent_ids','actions','agent_sources'})
        _need(req['format_version']=='2.0' and type(req['agent_sources']) is dict)
        self._bindings=_copy(req['agent_sources']);_need(set(self._bindings)<=set(self._agents),'INCOMPLETE')
        for values in self._bindings.values():_ids(values,self._sources)
        self._stages=_copy(stages)
        _need(type(self._stages) is list and 1<=len(self._stages)<=16)
        for stage in self._stages:
            _need(type(stage) is dict and set(stage)=={'stage_id','query'})
            _need(type(stage['stage_id']) is str and re.fullmatch(r'[a-z][a-z0-9._-]{0,63}',stage['stage_id']) is not None)
            _text(stage['query'],16384)
        _need(len({s['stage_id'] for s in self._stages})==len(self._stages),'CONFLICT')
        _need(type(allowed_actions) in (list,tuple) and all(type(v) is str for v in allowed_actions))
        for values in (required_skill_ids,required_agent_ids,required_source_ids):_need(type(values) in (list,tuple))
        self._allowed=_ids(list(allowed_actions),set(allowed_actions))
        self._mandatory_skills=_ids(list(required_skill_ids),set(self._skills))
        self._mandatory_agents=_ids(list(required_agent_ids),set(self._agents))
        self._mandatory_skills.update(_ids(req['skill_ids'],set(self._skills)))
        self._mandatory_agents.update(_ids(req['agent_ids'],set(self._agents)))
        self._required_actions=_ids(req['actions'],set(req['actions']) if type(req['actions']) is list and all(type(a) is str for a in req['actions']) else set())
        _need(self._required_actions<=self._allowed,'DENIED')
        self._mandatory_sources=_ids(list(required_source_ids),self._sources)
        _need(type(p['instructions']) is list and len(p['instructions'])<=1000)
        for d in p['instructions']:
            _need(type(d) is dict and set(d)=={'source_id','instruction_id','artifact_id','mandatory','page_bytes'})
            _need(type(d['mandatory']) is bool)
            if d['mandatory']:
                _need(d['source_id'] in self._sources,'INCOMPLETE');self._mandatory_sources.add(d['source_id'])
        descriptions={}
        _need(type(summaries) in (list,tuple) and len(summaries)<=2000)
        records={**self._skills,**self._agents}
        for row in summaries:
            _need(type(row) is dict and set(row)=={'record_id','metadata_digest','description'})
            key=row['record_id'];_need(type(key) is str and key in records,'INCOMPLETE')
            _need(key not in descriptions,'CONFLICT');_need(row['metadata_digest']==identity(records[key]),'DRIFT')
            _text(row['description'],4096);descriptions[key]=row['description']
        self._entries=[]
        for kind,group in (('SKILL',self._skills),('AGENT',self._agents)):
            for key,record in sorted(group.items()):
                if kind=='SKILL' and record['activation']=='DISABLED':continue
                self._entries.append(dict(record_id=key,kind=kind,name=record['name'],
                    description=descriptions.get(key,record['description'] if kind=='SKILL' else record['role']),
                    requested_actions=record['requested_actions'],
                    declared_prerequisites=record['dependencies'] if kind=='SKILL' else record['skill_ids']))
        self._engine=semantic_identity()
        self._snapshot=identity(dict(packet=p,stages=self._stages,entries=self._entries,allowed=sorted(self._allowed),
            required_skills=sorted(self._mandatory_skills),required_agents=sorted(self._mandatory_agents),
            required_sources=sorted(self._mandatory_sources),engine=self._engine,agent_policy=agent_policy,decision_scope=decision_scope))
        self._proposal=None;self._result=None;self._host=None;self._prepared_revision=None

    def __reduce__(self):raise TypeError('Selection sessions are local snapshots, not persisted grants')

    def _live(self):
        if self._engine!=semantic_identity():
            self._host=None;self._result=None
            raise ContractError('DRIFT')

    @property
    def snapshot_digest(self):
        self._live();return self._snapshot

    def catalog_page(self,*,offset=0,limit=128,expected_snapshot=None,view='FULL'):
        self._live()
        _need(view in ('FULL','INDEX'))
        _need(type(offset) is int and 0<=offset<=len(self._entries) and type(limit) is int and 1<=limit<=128)
        if offset or expected_snapshot is not None:_need(expected_snapshot==self._snapshot,'DRIFT')
        end=min(offset+limit,len(self._entries))
        entries=self._entries[offset:end]
        if view=='INDEX':
            entries=[dict(**{k:v for k,v in e.items() if k!='description'},description=e['description'][:160],
                description_complete=len(e['description'])<=160) for e in entries]
        return _copy(dict(format_version='1.0',snapshot_digest=self._snapshot,stages=self._stages,view=view,
            agent_policy=self._agent_policy,entries=entries,total_entries=len(self._entries),offset=offset,
            next_offset=end if end<len(self._entries) else None,authority='NOT_ADMITTED',
            scope='Untrusted discovery metadata, not full instruction acquisition or semantic completeness'))

    def catalog_details(self,record_ids,*,expected_snapshot):
        self._live();_need(expected_snapshot==self._snapshot,'DRIFT')
        _need(type(record_ids) is list and 1<=len(record_ids)<=32)
        chosen=_ids(record_ids,{e['record_id'] for e in self._entries})
        return _copy(dict(snapshot_digest=self._snapshot,entries=[e for e in self._entries if e['record_id'] in chosen],
            authority='NOT_ADMITTED',scope='Complete discovery descriptions, not full instruction bodies'))

    def propose(self,proposal):
        self._live()
        try:return self._propose(_copy(proposal))
        except BaseException:
            self._host=None;self._result=None;self._prepared_revision=None
            raise

    def _propose(self,p):
        _need(type(p) is dict and set(p)=={'format_version','snapshot_digest','revision','parent_digest','stages'})
        _need(p['format_version']=='1.0','UNSUPPORTED');_need(p['snapshot_digest']==self._snapshot,'DRIFT')
        revision=1 if self._proposal is None else self._proposal['revision']+1
        _need(type(p['revision']) is int and p['revision']==revision and revision<=8,'DRIFT')
        _need(p['parent_digest']==(None if self._proposal is None else identity(self._proposal)),'DRIFT')
        _need(type(p['stages']) is list and len(p['stages'])==len(self._stages),'INCOMPLETE')
        previous={} if self._proposal is None else {s['stage_id']:{r['requirement_id']:r for r in s['requirements']} for s in self._proposal['stages']}
        stage_plans=[];seen=set();uncertain=False;covered_actions=set()
        for row,stage in zip(p['stages'],self._stages):
            fields={'stage_id','requirements'}
            if self._agent_policy!='LEGACY':fields.add('agent_needs')
            if self._agent_policy=='SCOPE_BASED':fields.update(('skill_needs','required_guidance'))
            _need(type(row) is dict and set(row)==fields)
            _need(row['stage_id']==stage['stage_id'] and row['stage_id'] not in seen,'INCOMPLETE');seen.add(row['stage_id'])
            _need(type(row['requirements']) is list and 1<=len(row['requirements'])<=64)
            roots=set(self._mandatory_skills);agents=set(self._mandatory_agents);by_id={}
            for r in row['requirements']:
                _need(type(r) is dict and set(r)=={'requirement_id','evidence','skill_ids','agent_ids','state','confidence','reason'})
                key=r['requirement_id'];_need(type(key) is str and re.fullmatch(r'[a-z][a-z0-9._-]{0,63}',key) is not None)
                _need(key not in by_id,'CONFLICT');by_id[key]=r
                _text(r['evidence'],16384);_need(r['evidence'] in stage['query'],'DRIFT');_text(r['reason'],1024)
                chosen=_ids(r['skill_ids'],set(self._skills));actors=_ids(r['agent_ids'],set(self._agents))
                _need(r['state'] in ('SELECTED','NO_GUIDANCE','UNRESOLVED') and r['confidence'] in ('HIGH','MEDIUM','LOW'))
                _need(bool(chosen or actors) if r['state']=='SELECTED' else not chosen and not actors)
                old=previous.get(row['stage_id'],{}).get(key)
                if old is not None:
                    _need(r['evidence']==old['evidence'] and set(old['skill_ids'])<=chosen and set(old['agent_ids'])<=actors,'CONFLICT')
                roots.update(chosen);agents.update(actors)
                uncertain=uncertain or r['state']=='UNRESOLVED' or r['confidence']=='LOW'
            _need(set(previous.get(row['stage_id'],{}))<=set(by_id),'INCOMPLETE')
            raw_skills=set(roots);withheld=set();assessments=[];guidance=set();skill_assessments=[]
            if self._agent_policy=='SCOPE_BASED':
                roots,pending,skill_assessments=self._skill_needs(row,stage,roots)
                uncertain=uncertain or pending
                guidance=self._required_guidance(row,stage,agents)
            if self._agent_policy!='LEGACY':
                # Preserve the complete skill closure of every proposed actor,
                # even when its separate instruction body is later withheld.
                raw_bundle=_bundle_from_validated(self._catalog,project_id=self._project,skill_ids=sorted(roots),agent_ids=sorted(agents))
                roots.update(raw_bundle['selected_skill_ids'])
                agents,withheld,pending,assessments=self._agent_needs(row,stage,agents,guidance)
                uncertain=uncertain or pending
            bundle=_bundle_from_validated(self._catalog,project_id=self._project,skill_ids=sorted(roots),agent_ids=sorted(agents))
            _need(set(bundle['requested_actions'])<=self._allowed,'DENIED')
            covered_actions.update(bundle['requested_actions'])
            _need(agents<=set(self._bindings),'INCOMPLETE')
            sources=set(bundle['source_ids'])|self._mandatory_sources|{s for a in agents for s in self._bindings[a]}
            stage_plans.append(dict(stage_id=row['stage_id'],root_skill_ids=sorted(roots),skill_ids=bundle['selected_skill_ids'],
                agent_ids=sorted(agents),instruction_source_ids=sorted(sources),requirements=row['requirements'],
                withheld_agent_ids=sorted(withheld),agent_assessments=assessments,
                withheld_skill_ids=sorted(raw_skills-set(bundle['selected_skill_ids'])),skill_assessments=skill_assessments,
                required_guidance_agent_ids=sorted(guidance),
                guidance_only_agent_ids=sorted(guidance-{n['agent_id'] for n in assessments if n['decision']=='USE'}),
                engagement_candidate_agent_ids=sorted({n['agent_id'] for n in assessments if n['decision']=='USE'})))
        _need(self._required_actions<=covered_actions,'INCOMPLETE')
        result=dict(format_version='1.0',snapshot_digest=self._snapshot,proposal_digest=identity(p),revision=revision,
            stage_selection=stage_plans,status='REVIEW_REQUIRED' if uncertain else 'READY_FOR_PREPARATION',
            next_action='REFINE_WITH_CATALOG_OR_REQUEST_SCOPE' if uncertain else 'PREPARE_DECLARED_SELECTION',
            semantic_completeness='NOT_ESTABLISHED',authority='NOT_ADMITTED',confidence='MODEL_DECLARED_UNCALIBRATED',
            scope='Declared coverage and dependency closure only; not live rights, native delivery or model compliance')
        self._proposal=p;self._result=result;self._host=None;self._prepared_revision=None
        return _copy(result)

    def _agent_needs(self,row,stage,actors,guidance=frozenset()):
        needs=row['agent_needs'];_need(type(needs) is list and len(needs)<=1000)
        by_id={};approved=set(self._mandatory_agents)|guidance;pending=False
        descriptions={e['record_id']:e['description'] for e in self._entries if e['kind']=='AGENT'}
        for n in needs:
            _need(type(n) is dict and set(n)=={'agent_id','decision','need','evidence','specialty','expected_output','why_agent','confidence'})
            key=n['agent_id'];_need(type(key) is str and key in actors,'INCOMPLETE');_need(key not in by_id,'CONFLICT');by_id[key]=n
            _text(n['evidence'],16384);_need(n['evidence'] in stage['query'],'DRIFT');_text(n['why_agent'],1024)
            _need(n['decision'] in ('USE','OMIT','UNRESOLVED') and n['confidence'] in ('HIGH','MEDIUM','LOW'))
            if n['decision']=='USE':
                _need(n['need'] in ('SPECIALIST','INDEPENDENT_REVIEW','COORDINATION'))
                _text(n['specialty'],4096);_need(n['specialty'] in descriptions[key],'DRIFT')
                _text(n['expected_output'],1024);approved.add(key)
            else:
                _need(n['need']=='NONE' and n['specialty']=='' and n['expected_output']=='')
            pending=pending or n['decision']=='UNRESOLVED' or n['confidence']=='LOW'
        _need(actors-self._mandatory_agents<=set(by_id),'INCOMPLETE')
        if self._proposal is not None:
            old=next(r for r in self._proposal['stages'] if r['stage_id']==stage['stage_id'])
            _need({n['agent_id'] for n in old['agent_needs'] if n['decision']=='USE'}<=approved,'CONFLICT')
        return approved,actors-approved,pending,_copy(needs)

    def _skill_needs(self,row,stage,roots):
        needs=row['skill_needs'];_need(type(needs) is list and len(needs)<=1000)
        by_id={};approved=set(self._mandatory_skills);pending=False
        descriptions={e['record_id']:e['description'] for e in self._entries if e['kind']=='SKILL'}
        for n in needs:
            _need(type(n) is dict and set(n)=={'skill_id','decision','evidence','specialty','reason','confidence'})
            key=n['skill_id'];_need(type(key) is str and key in roots,'INCOMPLETE');_need(key not in by_id,'CONFLICT');by_id[key]=n
            _text(n['evidence'],16384);_need(n['evidence'] in stage['query'],'DRIFT');_text(n['reason'],1024)
            _need(n['decision'] in ('USE','OMIT','UNRESOLVED') and n['confidence'] in ('HIGH','MEDIUM','LOW'))
            if n['decision']=='USE':
                _text(n['specialty'],4096);_need(key in descriptions and n['specialty'] in descriptions[key],'DRIFT');approved.add(key)
            else:_need(n['specialty']=='')
            pending=pending or n['decision']=='UNRESOLVED' or n['confidence']=='LOW'
        _need(roots-self._mandatory_skills<=set(by_id),'INCOMPLETE')
        if self._proposal is not None:
            old=next(r for r in self._proposal['stages'] if r['stage_id']==stage['stage_id'])
            _need({n['skill_id'] for n in old['skill_needs'] if n['decision']=='USE'}<=approved,'CONFLICT')
        return approved,pending,_copy(needs)

    def _required_guidance(self,row,stage,actors):
        needs=row['required_guidance'];_need(type(needs) is list and len(needs)<=1000);chosen=set()
        descriptions={e['record_id']:e['description'] for e in self._entries if e['kind']=='AGENT'}
        for n in needs:
            _need(type(n) is dict and set(n)=={'agent_id','evidence','specialty','expected_output','reason'})
            key=n['agent_id'];_need(type(key) is str and key in actors,'INCOMPLETE');_need(key not in chosen,'CONFLICT')
            _need(bool(self._bindings.get(key)),'INCOMPLETE')
            _text(n['evidence'],16384);_need(n['evidence'] in stage['query'],'DRIFT')
            _text(n['specialty'],4096);_need(n['specialty'] in descriptions[key],'DRIFT')
            _text(n['expected_output'],1024);_text(n['reason'],1024);chosen.add(key)
        if self._proposal is not None:
            old=next(r for r in self._proposal['stages'] if r['stage_id']==stage['stage_id'])
            _need({n['agent_id'] for n in old['required_guidance']}<=chosen,'CONFLICT')
        return chosen

    def decision_record(self):
        """Export only a revalidatable first-round decision, never cached rights."""
        self._live();_need(self._decision_scope is not None,'DENIED')
        _need(self._result is not None and self._result['status']=='READY_FOR_PREPARATION','INCOMPLETE')
        _need(self._proposal['revision']==1,'UNSUPPORTED')
        return _copy(dict(snapshot_digest=self._snapshot,proposal=self._proposal))

    def prepare(self,sources,*,monitor=None):
        self._live();_need(self._result is not None,'UNAVAILABLE')
        _need(self._result['status']=='READY_FOR_PREPARATION','INCOMPLETE')
        from arexon.cli.workflow import WorkflowHost
        previous_host=self._host;self._host=None;self._prepared_revision=None
        p=_copy(self._packet);stages=self._result['stage_selection']
        p['requirements']=dict(format_version='2.0',skill_ids=sorted({k for s in stages for k in s['root_skill_ids']}),
            agent_ids=sorted({k for s in stages for k in s['agent_ids']}),actions=sorted(self._required_actions),agent_sources=self._bindings)
        for d in p['instructions']:
            if d['source_id'] in self._mandatory_sources:d['mandatory']=True
        if previous_host is not None and monitor is None:
            host=previous_host;host.replace_sources(sources)
        else:host=WorkflowHost(self._contracts,sources,project_id=self._project,monitor=monitor)
        data=canonical(p);records=[];cursor=None
        for _ in range(32):
            args=['context','plan','--input','-','--limit','128']+([] if cursor is None else ['--cursor',cursor])
            envelope,_=host.run(args,io.BytesIO(data))
            _need(envelope['outcome']=='OK',envelope['outcome']);records.extend(envelope['records']);cursor=envelope['next_cursor']
            if cursor is None:break
        _need(cursor is None,'INCOMPLETE');meta=host.client_metadata()
        context=next(r for r in meta['records'] if r['record_type']=='ContextPlan')
        _need(set(context['selected_skill_ids'])=={k for s in stages for k in s['skill_ids']},'DRIFT')
        _need(set(context['selected_agent_ids'])=={k for s in stages for k in s['agent_ids']},'DRIFT')
        _need({s['source_id'] for s in meta['sources']}=={k for s in stages for k in s['instruction_source_ids']},'INCOMPLETE')
        self._host=host;self._prepared_revision=self._proposal['revision']
        return host,_copy(dict(**self._result,context_plan_digest=meta['plan_digest'],scope_key=meta['scope_key'],
            typed_metadata_record_ids=[r['record_id'] for r in records],native_tokens='UNAVAILABLE',
            provider_calls_made_by_framework=0,model_invocation='HOST_SUPPLIED_NOT_AUTHENTICATED_BY_JSON'))

    def current_host(self):
        self._live();_need(self._host is not None and self._prepared_revision==self._proposal['revision'],'UNAVAILABLE')
        return self._host
