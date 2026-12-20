"""Bounded supplied-data packet for a client; no export, sink or native receipt."""
from arexon.contracts.validation import ContractError,canonical,strict_json,identity
from arexon.context.plan import prepare_context
from arexon.readers.pages import PreparedPages,plan_bytes,_digest_value


def _need(value,code='INVALID_INPUT'):
    if not value:raise ContractError(code)


class DeliveryPreview:
    """Immutable-byte snapshots plus detached selected metadata; not live authority."""
    def __init__(self,values,source_bytes,*,monitor=None,optional_source_ids=(),selection=None):
        _need(type(source_bytes) is dict and all(type(k) is str for k in source_bytes))
        measure=(lambda name,fn:fn()) if monitor is None else monitor.measure
        prepared=measure('context.prepare',lambda:prepare_context(**values))
        self._context_pin,self._scope=prepared['plan_digest'],prepared['scope_key']
        subjects={r['record_id']:r for r in strict_json(canonical(values['subjects']))}
        required={p['instruction']['source_id']:p for p in prepared['instructions']}
        _need(type(optional_source_ids) in (list,tuple) and all(type(k) is str for k in optional_source_ids))
        optional={x['instruction']['source_id'] for x in values['instruction_inputs'] if not x['instruction']['required']}|set(optional_source_ids)
        _need(optional<=set(prepared['context_record']['source_ids']),'INCOMPLETE')
        _need(not optional.intersection(required),'DENIED')
        order=list(required)+sorted(set(prepared['context_record']['source_ids'])-set(required)-optional)
        self._snapshots=[];self._instruction_index={};sources=[]
        excluded=[dict(source_id=k,reason='DECLARED_OPTIONAL_UNSELECTED') for k in sorted(optional)]
        for source_id in order:
            source=subjects[source_id];raw=source_bytes.get(source_id)
            _need(type(raw) is bytes,'INCOMPLETE')
            _need(source['encoding']=='UTF-8','UNSUPPORTED')
            manifest=required[source_id]['manifest'] if source_id in required else plan_bytes(raw,source_id=source_id,source_revision=source['revision'])
            _need(source['byte_length']==len(raw),'DRIFT')
            import hashlib
            _need(source['digest']=='sha256:'+hashlib.sha256(raw).hexdigest(),'DRIFT')
            if manifest is None:
                excluded.append(dict(source_id=source_id,reason='EMPTY_TASK_DATA'));continue
            pin=identity(manifest)
            snapshot=measure('pages.prepare',lambda:PreparedPages(raw,manifest,expected_plan=pin,expected_scope=self._scope,current_scope=self._scope))
            self._snapshots.append((source_id,pin,snapshot))
            sources.append(dict(source_id=source_id,source_revision=source['revision'],role='REQUIRED_INSTRUCTION' if source_id in required else 'TASK_DATA',manifest=manifest))
            if source_id in required:self._instruction_index[required[source_id]['instruction']['record_id']]=(pin,snapshot,source)
        ids={p['record_id'] for p in prepared['bundle']['pins']}
        records={prepared['task']['record_id']:prepared['task'],prepared['context_record']['record_id']:prepared['context_record']}
        for record in subjects.values():
            if record['record_type']=='Artifact':records[record['record_id']]=record
        for group in values['catalog'].values():
            for record in group:
                if record['record_id'] in ids:records[record['record_id']]=record
        for source in sources:records[source['source_id']]=subjects[source['source_id']]
        for preview in prepared['instructions']:
            for key in ('instruction','manifest_artifact'):
                record=preview[key];records[record['record_id']]=record
        content_groups={}
        for source in sources:content_groups.setdefault(source['manifest']['source_digest'],[]).append(source['source_id'])
        # Equal text never erases distinct provenance, scope or required receipts.
        duplicates=[dict(source_digest=digest,source_ids=ids) for digest,ids in sorted(content_groups.items()) if len(ids)>1]
        self._metadata=strict_json(canonical(dict(format_version='1.0',context_plan_digest=self._context_pin,scope_key=self._scope,
            task_id=prepared['task']['record_id'],context_id=prepared['context_record']['record_id'],records=[records[k] for k in sorted(records)],
            acceptance=values['acceptance'],sources=sources,content_equivalence=duplicates,excluded_sources=excluded,excluded_instructions=prepared['excluded_instructions'],
            client_delivery='UNKNOWN',source_observation='NOT_RUN',current_authority='NOT_ADMITTED',storage='NOT_RUN',
            selection=selection,selected_skills=len(prepared['bundle']['selected_skill_ids']),selected_agents=len(prepared['bundle']['selected_agent_ids']),
            instructions=len(prepared['instructions']),pages=sum(len(s['manifest']['pages']) for s in sources))))
        self._pin=identity(self._metadata);self._metadata['plan_digest']=self._pin
        if monitor is not None:monitor.context(serialized_context_bytes=len(canonical(self._metadata)),selected_skills=self._metadata['selected_skills'],
            selected_agents=self._metadata['selected_agents'],instructions=self._metadata['instructions'],pages=self._metadata['pages'])

    def __reduce__(self):raise TypeError('Delivery previews are memory-only, not persisted receipt or authority')

    def metadata(self):return strict_json(canonical(self._metadata))

    def check(self,*,expected_plan,current_scope):
        _digest_value(expected_plan);_digest_value(current_scope)
        _need(expected_plan==self._pin and current_scope==self._scope,'DRIFT')

    def iter_pages(self,*,expected_plan,current_scope):
        self.check(expected_plan=expected_plan,current_scope=current_scope)
        for _,pin,snapshot in self._snapshots:
            self.check(expected_plan=expected_plan,current_scope=current_scope)
            yield from snapshot.iter_pages(expected_plan=pin,current_scope=current_scope)

    def instruction_page(self,instruction_id,ordinal,*,expected_manifest,current_scope):
        _need(type(instruction_id) is str);_digest_value(expected_manifest)
        self.check(expected_plan=self._pin,current_scope=current_scope)
        _need(instruction_id in self._instruction_index,'UNAVAILABLE')
        pin,snapshot,source=self._instruction_index[instruction_id]
        return snapshot.page(ordinal,expected_plan=expected_manifest,current_scope=current_scope),strict_json(canonical(source))
