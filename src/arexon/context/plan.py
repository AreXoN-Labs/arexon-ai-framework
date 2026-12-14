"""BP05 deterministic supplied task/bundle/instruction composition, without IO."""
from arexon.contracts.supplied import SuppliedContracts
from arexon.contracts.validation import ContractError,canonical,strict_json,identity
from arexon.extensions.metadata import select_bundle
from arexon.readers.instruction import validate_instruction_preview
from arexon.readers.pages import scope_key,_digest_value
from arexon.workflows.task import prepare_task


def _need(value,code='INVALID_INPUT'):
    if not value:raise ContractError(code)


def prepare_context(task,acceptance,subjects,catalog,instruction_inputs,*,contracts,context,
                    context_id,expected_scope,current_scope,skill_ids=(),agent_ids=()):
    """Prepare typed records over supplied data; not a current-authority/cache gate.

    Mandatory instructions remain complete in caller-declared order; native hierarchy
    is unknown. No summaries, truncation, budget reservations or paid calls occur.
    Raw instruction bytes are transient validation input, never returned as state.
    """
    _need(type(contracts) is SuppliedContracts)
    subjects=strict_json(canonical(subjects))
    catalog=strict_json(canonical(catalog))
    prepared=prepare_task(task,acceptance,subjects,contracts=contracts);task=prepared['task']
    bundle=select_bundle(catalog,contracts=contracts,project_id=task['project_id'],skill_ids=skill_ids,agent_ids=agent_ids)
    ledger={}
    def bind(record):
        key=record['record_id'];digest=identity(record)
        _need(key not in ledger or ledger[key]==digest,'DRIFT');ledger[key]=digest
    bind(task)
    for record in subjects:bind(record)
    for records in catalog.values():
        for record in records:bind(record)
    context=strict_json(canonical(context));key=scope_key(context)
    _digest_value(expected_scope);_digest_value(current_scope)
    _need(key==expected_scope==current_scope,'DRIFT')
    _need(context['project_id']==task['project_id'] and context['source_set_digest']==prepared['source_set_digest'] and
          context['bundle_digest']==bundle['selection_digest'],'DRIFT')
    by_id={s['record_id']:s for s in subjects};source_ids=set(task['source_ids'])
    _need(set(bundle['source_ids'])<=source_ids,'INCOMPLETE')
    for source in bundle['source_records']:
        _need(source==by_id[source['record_id']],'DRIFT')
    _need(type(instruction_inputs) is list and len(instruction_inputs)<=1000)
    previews=[];required=[];excluded=[];seen=set(by_id);instruction_sources=set()
    for item in instruction_inputs:
        _need(type(item) is dict and all(type(k) is str for k in item) and
              set(item)=={'raw','instruction','artifact','manifest'})
        _need(type(item['raw']) is bytes)
        instruction=contracts.record(item['instruction'],'Instruction')
        artifact=contracts.record(item['artifact'],'Artifact')
        bind(instruction);bind(artifact)
        _need(instruction['record_id'] not in seen and artifact['record_id'] not in seen,'CONFLICT')
        seen.update((instruction['record_id'],artifact['record_id']))
        source=by_id.get(instruction['source_id'])
        _need(source is not None and source['record_type']=='Source' and source['record_id'] in source_ids,'INCOMPLETE')
        _need(source['record_id'] not in instruction_sources,'CONFLICT');instruction_sources.add(source['record_id'])
        preview=validate_instruction_preview(item['raw'],source,instruction,artifact,item['manifest'],
            contracts=contracts,expected_scope=key,current_scope=key)
        selected=source['record_id'] in bundle['source_ids']
        _need(not selected or instruction['required'],'DENIED')
        if instruction['required']:
            required.append(instruction['record_id']);previews.append(preview)
        else:excluded.append(dict(instruction_id=instruction['record_id'],reason='DECLARED_OPTIONAL_UNSELECTED'))
    _need(set(bundle['source_ids'])<=instruction_sources,'INCOMPLETE')
    record=contracts.record(dict(record_type='ContextPlan',schema_version='1.0',record_id=context_id,
        project_id=task['project_id'],revision=1,created_at=task['created_at'],task_id=task['record_id'],profile=task['profile'],
        required_instruction_ids=required,selected_skill_ids=bundle['selected_skill_ids'],selected_agent_ids=bundle['selected_agent_ids'],
        source_ids=sorted(source_ids),source_set_digest=prepared['source_set_digest'],policy_digest=context['policy_digest'],
        config_digest=context['config_digest'],native_context_limit=None,requested_budget=None,required_coverage='UNKNOWN',
        transform='NONE',transform_version=context['transform_version'],status='NOT_RUN'),'ContextPlan')
    data=dict(context_record=record,task=task,task_digest=prepared['task_digest'],acceptance_digest=prepared['acceptance_digest'],
              subject_pins=prepared['subject_pins'],bundle=bundle,instructions=previews,excluded_instructions=excluded,scope_key=key)
    return dict(**data,plan_digest=identity(data),preparation='VALID_SUPPLIED_METADATA_AND_BYTES',
                current_authority='NOT_ADMITTED',checks='NOT_RUN',source_observation='NOT_RUN',storage='NOT_RUN',
                sink_receipt='NOT_OBSERVED',client_delivery='UNKNOWN',active_coverage='UNKNOWN',application='NOT_RUN',
                telemetry=dict(status='UNAVAILABLE',native_input_tokens=None,native_output_tokens=None,native_cache_tokens=None))
