"""C08 supplied-data workflow host; no FILE/store/client admission from argv/JSON."""
import re
import json
from arexon.contracts import header
from arexon.contracts.supplied import SuppliedContracts
from arexon.contracts.validation import ContractError,canonical,strict_json,identity,EXIT_CODES
import hashlib
from arexon.workflows.task import prepare_task
from arexon.workflows.selection import resolve_requirements
from arexon.workflows.matching import MetadataMatcher,selection_identity
from arexon.extensions.metadata import validate_catalog
from arexon.context.delivery import DeliveryPreview
from arexon.readers.pages import CONTEXT_KEYS,plan_bytes,scope_key
from arexon.performance import PerformanceMonitor


def _need(value,code='INVALID_INPUT'):
    if not value:raise ContractError(code)


def _sources(sources):
    _need(type(sources) is dict)
    _need(all(type(k) is str and re.fullmatch(r'src-[0-9a-f]{32}',k) and type(v) is bytes for k,v in sources.items()))
    return dict(sources)


class WorkflowHost:
    """Explicit host-owned immutable supplied bytes, not a filesystem capability.

    One ephemeral cache binds the complete input metadata and immutable source pool.
    Reuse never proves live FILE/access freshness, authority or native retention.
    """
    def __init__(self,contracts,sources,*,project_id,monitor=None):
        _need(type(contracts) is SuppliedContracts)
        _need(type(project_id) is str and re.fullmatch(r'prj-[0-9a-f]{32}',project_id) is not None)
        _need(monitor is None or type(monitor) is PerformanceMonitor)
        self._contracts,self._sources,self._project=contracts,_sources(sources),project_id
        self._monitor=monitor or PerformanceMonitor();self._cache_key=None;self._delivery=None
        self._source_generation=0
        self._index=None;self._index_key=None;self._recommendation=None

    def __reduce__(self):raise TypeError('Workflow hosts are local, not persisted grants')

    def _clear(self,event):
        if self._delivery is not None:self._monitor.cache(event)
        self._delivery=None;self._cache_key=None;self._monitor.clear_context()
        self._recommendation=None

    def replace_sources(self,sources):
        """Trusted host refresh of supplied snapshots, never a live FILE observer.

        Invalid inputs leave the old pool intact. Changes discard cached eligibility;
        retained old DeliveryPreview objects remain historical immutable snapshots.
        """
        replacement=_sources(sources)
        if replacement!=self._sources:
            self._clear('SOURCES_CHANGED');self._sources=replacement;self._source_generation+=1

    def _packet(self,stream):
        raw=stream.read(1048577);_need(type(raw) is bytes)
        packet=strict_json(raw)
        keys={'format_version','task','acceptance','subjects','catalog','requirements','instructions','context_seed','context_id'}
        _need(type(packet) is dict and set(packet)==keys)
        _need(packet['format_version'] in ('1.0','2.0'),'UNSUPPORTED')
        return packet

    def _task(self,packet):
        result=prepare_task(packet['task'],packet['acceptance'],packet['subjects'],contracts=self._contracts)
        _need(result['task']['project_id']==self._project,'DENIED')
        return result

    def _resolve(self,packet):
        requirements=packet['requirements'];self._recommendation=None
        if packet['format_version']=='1.0':
            _need(type(requirements) is dict and set(requirements)=={'skill_ids','agent_id','actions'})
            result=resolve_requirements(packet['catalog'],requirements,contracts=self._contracts,project_id=self._project)
            result['root_skill_ids']=requirements['skill_ids'];result['instruction_source_ids']=result['bundle']['source_ids']
            return result
        _need(type(requirements) is dict and requirements.get('format_version')=='2.0')
        intent=set(requirements) in ({'format_version','intent','agent_sources'},{'format_version','intent','agent_sources','applicability'})
        _need(intent or set(requirements)=={'format_version','skill_ids','agent_ids','actions','agent_sources'})
        if intent:
            profile=requirements.get('applicability');signature=identity(dict(catalog=packet['catalog'],applicability=profile,selector=selection_identity()))
            if self._index is None or signature!=self._index_key:
                self._monitor.cache('INDEX_MISS')
                self._index=self._monitor.measure('intent.index',lambda:MetadataMatcher(packet['catalog'],contracts=self._contracts,project_id=self._project,applicability=profile));self._index_key=signature
            else:self._monitor.cache('INDEX_HIT')
            recommendation=self._monitor.measure('intent.match',lambda:self._index.recommend(requirements['intent']))
            self._recommendation=recommendation
            result=dict(bundle=recommendation['bundle'],root_skill_ids=recommendation['requirements']['skill_ids'],basis=recommendation['basis'])
        else:
            declared={k:v for k,v in requirements.items() if k!='agent_sources'}
            result=resolve_requirements(packet['catalog'],declared,contracts=self._contracts,project_id=self._project);result['root_skill_ids']=declared['skill_ids']
        bindings=requirements['agent_sources'];_need(type(bindings) is dict)
        agents={r['record_id'] for r in packet['catalog']['agents']};sources={r['record_id'] for r in packet['catalog']['sources']}
        _need(set(bindings)<=agents,'INCOMPLETE')
        for values in bindings.values():
            _need(type(values) is list and 1<=len(values)<=1000 and all(type(v) is str for v in values))
            _need(len(values)==len(set(values)),'CONFLICT');_need(set(values)<=sources,'INCOMPLETE')
        chosen=result['bundle']['selected_agent_ids'];_need(set(chosen)<=set(bindings),'INCOMPLETE')
        result['instruction_source_ids']=sorted(set(result['bundle']['source_ids'])|{s for a in chosen for s in bindings[a]}|set(self._recommendation['mandatory_source_ids'] if self._recommendation is not None else []))
        return result

    def _prepare(self,packet,fingerprint,metadata_bytes):
        if self._delivery is not None and fingerprint==self._cache_key:
            self._monitor.cache('HIT');return self._delivery
        self._monitor.cache('MISS')
        self._delivery=None;self._cache_key=None
        prepared=self._monitor.measure('task.prepare',lambda:self._task(packet))
        resolved=self._monitor.measure('requirements.resolve',lambda:self._resolve(packet))
        seed=packet['context_seed'];_need(type(seed) is dict and set(seed)==CONTEXT_KEYS-{'project_id','source_set_digest','bundle_digest'})
        context=dict(seed,project_id=self._project,source_set_digest=prepared['source_set_digest'],bundle_digest=resolved['bundle']['selection_digest'])
        key=scope_key(context);subjects={r['record_id']:r for r in packet['subjects']}
        known_sources={r['record_id'] for r in packet['catalog']['sources']}|{k for k,r in subjects.items() if r['record_type']=='Source'}
        requests=packet['instructions'];_need(type(requests) is list and len(requests)<=1000)
        descriptors={};seen=set()
        for d in requests:
            _need(type(d) is dict and set(d)=={'source_id','instruction_id','artifact_id','mandatory','page_bytes'})
            _need(type(d['mandatory']) is bool and type(d['page_bytes']) is int and 1024<=d['page_bytes']<=65536)
            for field,prefix in (('source_id','src'),('instruction_id','ins'),('artifact_id','art')):
                _need(type(d[field]) is str and re.fullmatch(prefix+r'-[0-9a-f]{32}',d[field]) is not None)
            _need(d['source_id'] in known_sources,'INCOMPLETE')
            previous=descriptors.get(d['source_id'])
            if previous is not None:
                _need(all(previous[k]==d[k] for k in ('instruction_id','artifact_id','page_bytes')),'CONFLICT')
                previous['mandatory']=previous['mandatory'] or d['mandatory']
                continue
            _need(d['instruction_id'] not in seen and d['artifact_id'] not in seen,'CONFLICT')
            seen.update((d['instruction_id'],d['artifact_id']));descriptors[d['source_id']]=dict(d)
        _need(set(resolved['instruction_source_ids'])<=set(descriptors),'INCOMPLETE')
        items=[];optional=[]
        for d in descriptors.values():
            required=d['mandatory'] or d['source_id'] in resolved['instruction_source_ids']
            if not required:
                if d['source_id'] in prepared['task']['source_ids']:optional.append(d['source_id'])
                continue
            source=subjects.get(d['source_id']);_need(source is not None and source['record_type']=='Source','INCOMPLETE')
            raw=self._sources.get(d['source_id']);_need(type(raw) is bytes,'INCOMPLETE')
            manifest=self._monitor.measure('instruction.prepare',lambda:plan_bytes(raw,source_id=source['record_id'],source_revision=source['revision'],page_bytes=d['page_bytes']))
            _need(manifest is not None,'INCOMPLETE')
            base=dict(schema_version='1.0',project_id=self._project,revision=1,created_at=packet['task']['created_at'])
            instruction=dict(base,record_type='Instruction',record_id=d['instruction_id'],source_id=d['source_id'],scope_id=key,
                authority_role='UNRESOLVED',authority_observation_id=None,required=True,page_bytes=d['page_bytes'],page_count=len(manifest['pages']),
                plan_digest=identity(manifest),program_read=False,emitted_count=0,client_delivery='UNAVAILABLE',active_coverage='UNKNOWN',application='NOT_CHECKED',manifest_artifact_id=d['artifact_id'])
            artifact=dict(base,record_type='Artifact',record_id=d['artifact_id'],digest=identity(manifest),byte_length=len(canonical(manifest)),media_type='application/json',
                ownership='OWNED',publication_state='TEMPORARY',retention='METADATA_ONLY',source_ids=[d['source_id']])
            items.append(dict(raw=raw,instruction=instruction,artifact=artifact,manifest=manifest))
        values=dict(task=packet['task'],acceptance=packet['acceptance'],subjects=packet['subjects'],catalog=packet['catalog'],instruction_inputs=items,
            contracts=self._contracts,context=context,context_id=packet['context_id'],expected_scope=key,current_scope=key,
            skill_ids=resolved['root_skill_ids'],agent_ids=resolved['bundle']['selected_agent_ids'])
        stage_selection=[]
        if self._recommendation is not None:
            bindings=packet['requirements']['agent_sources']
            for stage in self._recommendation['stages']:
                stage_selection.append(dict(stage_id=stage['stage_id'],root_skill_ids=stage['root_skill_ids'],skill_ids=stage['bundle']['selected_skill_ids'],agent_ids=stage['agent_ids'],
                    instruction_source_ids=sorted(set(stage['bundle']['source_ids'])|{s for a in stage['agent_ids'] for s in bindings[a]}|set(stage['mandatory_source_ids'])),
                    intent_facets=stage.get('intent_facets',[]),selection_status=stage.get('selection_status','LEXICAL_ONLY'),unresolved_facets=stage.get('unresolved_facets',[]),agent_unresolved_facets=stage.get('agent_unresolved_facets',[])))
        requirements=packet['requirements'];display={k:v for k,v in requirements.items() if k not in ('applicability','agent_sources')}
        if 'agent_sources' in requirements:display['agent_sources']={a:requirements['agent_sources'][a] for a in resolved['bundle']['selected_agent_ids']}
        explicit_sources=set(self._recommendation['mandatory_source_ids']) if self._recommendation is not None else set()
        delivery=DeliveryPreview(values,self._sources,monitor=self._monitor,optional_source_ids=optional,
            selection=dict(requirements=display,requirements_projection='SELECTED_DISPLAY_ONLY_NOT_A_RUNNABLE_REQUEST',requirements_digest=identity(requirements),request_digest=fingerprint[0],
                applicability_digest=identity(requirements.get('applicability')),instruction_requests_digest=identity(requests),basis=resolved['basis'],
                mandatory_instruction_ids=[d['instruction_id'] for d in descriptors.values() if d['mandatory'] or d['source_id'] in explicit_sources],stage_selection=stage_selection,selector_identity=fingerprint[2]))
        meta=delivery.metadata();source_records={s['record_id']:s for s in packet['catalog']['sources']}
        source_records.update({k:v for k,v in subjects.items() if v['record_type']=='Source'})
        self._monitor.selection(available_skills=len(packet['catalog']['skills']),available_agents=len(packet['catalog']['agents']),
            available_instruction_sources=len(descriptors),instruction_requests=len(requests),unique_instruction_requests=len(descriptors),
            canonical_request_metadata_bytes=metadata_bytes,declared_available_instruction_bytes=sum(source_records[k]['byte_length'] for k in descriptors),
            verified_selected_content_bytes=sum(s['manifest']['source_byte_length'] for s in meta['sources']))
        _need(fingerprint[2]==selection_identity(),'DRIFT')
        self._cache_key,self._delivery=fingerprint,delivery
        return delivery

    def _handoff_artifact(self,meta,context):
        artifact=header('Artifact','art-');artifact.update(project_id=self._project,digest=identity(meta),byte_length=len(canonical(meta)),media_type='application/json',
            ownership='OWNED',publication_state='TEMPORARY',retention='METADATA_ONLY',source_ids=context['source_ids'])
        return self._contracts.record(artifact,'Artifact')

    def _record_page(self,records,options,query):
        limit=options.get('--limit','100');_need(re.fullmatch(r'[1-9][0-9]{0,2}',limit) is not None)
        limit=int(limit);_need(limit<=128)
        pin=identity(dict(query=query,limit=limit));offset=0;cursor=options.get('--cursor')
        if cursor is not None:
            match=re.fullmatch(r'c1\.([0-9a-f]{64})\.([1-9][0-9]{0,3})',cursor)
            _need(match is not None)
            _need('sha256:'+match[1]==pin,'DRIFT');offset=int(match[2])
            _need(offset<len(records) and offset%limit==0,'DRIFT')
        end=min(offset+limit,len(records))
        return records[offset:end],None if end==len(records) else 'c1.'+pin[7:]+'.'+str(end)

    def run(self,arguments,stream):
        try:
            result=self._run(arguments,stream);self._monitor.request(result[0]['outcome']);return result
        except BaseException as error:
            # Include final envelope construction/validation in the cleanup
            # boundary; preserve the existing C08 mapping of raised failures.
            self._clear('REQUEST_FAILED')
            outcome=error.code if isinstance(error,ContractError) and error.code in EXIT_CODES and error.code!='OK' else 'CANCELLED' if isinstance(error,KeyboardInterrupt) else 'UNAVAILABLE' if isinstance(error,OSError) else 'INVALID_INPUT' if isinstance(error,ValueError) else 'FAILED'
            self._monitor.request(outcome)
            raise

    def _run(self,arguments,stream):
        operation='workflow.request';records=[];page=None;outcome='OK';human='';next_cursor=None
        try:
            _need(type(arguments) is list and all(type(v) is str for v in arguments) and len(arguments)<=24)
            _need(len(arguments)>=2)
            group,command,*rest=arguments
            allowed={('task','prepare'):{'--input','--criteria'},('task','show'):{'--input','--id'},('status','task'):{'--input'},
                ('context','plan'):{'--input','--limit','--cursor'},('context','show'):{'--input','--id','--expected-plan','--limit','--cursor'},('context','recommend'):{'--input','--limit','--cursor'},
                ('task','handoff'):{'--input','--adapter','--expected-plan'},('read','page'):{'--input','--instruction','--ordinal','--expected-plan'},
                ('skills','validate'):{'--input','--limit','--cursor'},('agents','plan'):{'--input','--limit','--cursor'}}
            _need((group,command) in allowed,'UNSUPPORTED');operation=group+'.'+command;_need(len(rest)%2==0)
            options={}
            for flag,value in zip(rest[::2],rest[1::2]):
                _need(flag in allowed[(group,command)] and flag not in options);options[flag]=value
            _need(options.get('--input')=='-','DENIED')
            packet=self._monitor.measure('request.decode',lambda:self._packet(stream))
            encoded=self._monitor.measure('request.identity',lambda:canonical(packet))
            fingerprint=('sha256:'+hashlib.sha256(encoded).hexdigest(),self._source_generation,selection_identity())
            if self._cache_key is not None and self._cache_key!=fingerprint:self._clear('SELECTOR_CHANGED' if self._cache_key[2]!=fingerprint[2] else 'INPUT_CHANGED')
            if (group,command) in (('task','prepare'),('task','show'),('status','task')):
                if command=='prepare':_need(options.get('--criteria')=='-','DENIED')
                prepared=self._monitor.measure('task.prepare',lambda:self._task(packet))
                if command=='show':_need(options.get('--id')==prepared['task']['record_id'],'UNAVAILABLE')
                records=[prepared['task']]
                if command=='prepare':records.append(prepared['acceptance_artifact'])
                human='Supplied task metadata: '+prepared['task']['record_id']+' '+prepared['task']['state']+'. Checks/storage NOT_RUN.'
            elif group in ('skills','agents') or (group=='context' and command=='recommend'):
                self._monitor.measure('task.prepare',lambda:self._task(packet))
                if group=='skills':
                    self._monitor.measure('catalog.validate',lambda:validate_catalog(packet['catalog'],contracts=self._contracts,project_id=self._project))
                    records=sorted(packet['catalog']['skills'],key=lambda r:r['record_id'])
                    human='Supplied skill metadata validated; provenance/rights/source observation NOT_RUN. No activation.'
                else:
                    selection=self._monitor.measure('requirements.resolve',lambda:self._resolve(packet))
                    selected={r['record_id'] for r in selection['bundle']['pins']}
                    selected.update(selection['instruction_source_ids'])
                    records=sorted([r for values in packet['catalog'].values() for r in values if r['record_id'] in selected],key=lambda r:r['record_id'])
                    human='Supplied declared agent/skill dependency plan only; authority NOT_ADMITTED. No launch or instruction acquisition.'
                records,next_cursor=self._record_page(records,options,dict(operation=operation,request=fingerprint[0],source_generation=fingerprint[1],selector=fingerprint[2]))
            else:
                delivery=self._prepare(packet,fingerprint,len(encoded));meta=self._monitor.measure('context.inspect',delivery.metadata)
                context=next(r for r in meta['records'] if r['record_type']=='ContextPlan')
                if group=='context':
                    if command=='show':_need(options.get('--id')==context['record_id'],'UNAVAILABLE')
                    if '--expected-plan' in options:delivery.check(expected_plan=options['--expected-plan'],current_scope=meta['scope_key'])
                    # The typed response carries both packet and per-instruction pins.
                    # The packet pin hashes canonical metadata excluding its own pin.
                    body={k:v for k,v in meta.items() if k!='plan_digest'}
                    plan_artifact=header('Artifact','art-');plan_artifact.update(project_id=self._project,digest=meta['plan_digest'],byte_length=len(canonical(body)),
                        media_type='application/vnd.arexon.delivery-plan+json',ownership='OWNED',publication_state='TEMPORARY',retention='METADATA_ONLY',source_ids=context['source_ids'])
                    plan_artifact.update(record_id='art-'+hashlib.sha256(('delivery-plan:'+meta['plan_digest']).encode()).hexdigest()[:32],created_at=context['created_at'])
                    _need(plan_artifact['record_id'] not in {r['record_id'] for r in meta['records']},'CONFLICT')
                    by_id={r['record_id']:r for r in meta['records'] if r['record_type']=='Instruction'}
                    instructions=[by_id[k] for k in context['required_instruction_ids']]
                    manifests={r['manifest_artifact_id'] for r in instructions}
                    records=[context,self._contracts.record(plan_artifact,'Artifact')]+instructions+[r for r in meta['records'] if r['record_id'] in manifests]
                    records,next_cursor=self._record_page(records,options,dict(operation=operation,plan=meta['plan_digest'],request=fingerprint[0],source_generation=fingerprint[1],selector=fingerprint[2]))
                    human='Supplied context '+context['record_id']+': '+str(meta['instructions'])+' instructions; '+str(meta['selected_skills'])+' skills; native coverage UNKNOWN.'
                elif group=='read':
                    number=options.get('--ordinal','');_need(re.fullmatch(r'0|[1-9][0-9]{0,3}',number) is not None)
                    frame,source=self._monitor.measure('page.read',lambda:delivery.instruction_page(options.get('--instruction'),int(number),expected_manifest=options.get('--expected-plan'),current_scope=meta['scope_key']))
                    page={k:frame[k] for k in ('source_id','source_digest','plan_digest','ordinal','offset','byte_length','text')};page['content_digest']=frame['chunk_digest']
                    records=[source];human='Escaped supplied page '+str(frame['ordinal'])+'; use JSON/JSONL for exact decoded text; native delivery UNKNOWN.\n'+json.dumps(frame['text'],ensure_ascii=True)
                else:
                    _need(options.get('--adapter')=='codex','UNSUPPORTED');delivery.check(expected_plan=options.get('--expected-plan'),current_scope=meta['scope_key'])
                    artifact=self._monitor.measure('client.prepare',lambda:self._handoff_artifact(meta,context))
                    records=[artifact,context];human='Supplied inert client packet prepared in memory; no file export, client launch or native receipt.'
        except BaseException as error:
            records=[];page=None;next_cursor=None;self._clear('REQUEST_FAILED')
            if isinstance(error,ContractError):outcome=error.code if error.code in EXIT_CODES and error.code!='OK' else 'FAILED'
            elif isinstance(error,OSError):outcome='UNAVAILABLE'
            elif isinstance(error,KeyboardInterrupt):outcome='CANCELLED'
            else:raise
            human='Supplied workflow request rejected: '+outcome+'. No external action was taken.'
        if next_cursor is not None:human+=' Metadata page only; more records follow via next_cursor. No completeness or native-delivery claim.'
        value=header('OperationEnvelope','op-');status='PASS' if outcome=='OK' else 'BLOCKED' if outcome in ('DENIED','UNSUPPORTED','INCOMPLETE','UNAVAILABLE') else 'FAIL'
        value.update(project_id=self._project,operation=operation,outcome=outcome,check_status=status,
            scope='Supplied workflow only; no FILE/state/current authority/installed CLI/native client qualification',exit_code=EXIT_CODES[outcome],
            record_refs=[r['record_id'] for r in records],diagnostics=[] if outcome=='OK' else [dict(code=outcome,scope='workflow.request',message='Supplied request rejected',remedy='Check closed arguments, metadata, source bytes and exact identities; no external action was taken',status=status)],
            page=page,records=records,next_cursor=next_cursor,data_digest=identity(dict(records=records,page=page,next_cursor=next_cursor)))
        return self._contracts.record(value,'OperationEnvelope'),human

    def client_metadata(self):
        self._check_selector()
        _need(self._delivery is not None,'UNAVAILABLE');return self._delivery.metadata()

    def client_packet(self,*,expected_plan,current_scope):
        self._check_selector()
        _need(self._delivery is not None,'UNAVAILABLE');self._delivery.check(expected_plan=expected_plan,current_scope=current_scope);return self._delivery

    def performance_report(self):return self._monitor.report()

    def recommendation_metadata(self):
        self._check_selector()
        _need(self._recommendation is not None,'UNAVAILABLE');return strict_json(canonical(self._recommendation))

    def _check_selector(self):
        engine=selection_identity()
        stale=self._cache_key is not None and self._cache_key[2]!=engine
        stale=stale or self._recommendation is not None and self._recommendation['selector_identity']!=engine
        if stale:self._clear('SELECTOR_CHANGED')
