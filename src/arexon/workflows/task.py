"""BP05 supplied Task/AcceptancePlan preparation, not state transition or real CLI."""
import re
from arexon.contracts.supplied import SuppliedContracts
from arexon.contracts.validation import ContractError, canonical, strict_json, identity, EXIT_CODES, utc
from arexon.policies import portable_path
from arexon.extensions import _acyclic


def _need(value,code='INVALID_INPUT'):
    if not value:raise ContractError(code)


def prepare_task(task,acceptance,subjects,*,contracts):
    """Validate a draft and references without evaluating checks, grants or source IO."""
    prepared = validate_task_baseline(task, acceptance, subjects, contracts=contracts)
    _need(prepared['task']['revision'] == 1, 'DENIED')
    return prepared


def validate_task_baseline(task, acceptance, subjects, *, contracts):
    """Validate metadata for an immutable acceptance baseline."""
    _need(type(contracts) is SuppliedContracts)
    task=contracts.record(task,'Task');acceptance=contracts.sidecar(acceptance,'AcceptancePlan')
    _need(task['state']=='PLANNED' and task['revision']==task['acceptance_baseline_revision'],'DENIED')
    _need(task['owner']['assurance']=='SELF_DECLARED' and task['owner']['role'] in ('USER','AUTHOR'),'DENIED')
    _need(not task['prerequisite_ids'],'INCOMPLETE')  # No imported VERIFIED prerequisite grants eligibility.
    _need(type(subjects) is list and len(subjects)<=1000)
    subjects=strict_json(canonical(subjects));by_id={}
    for value in subjects:
        _need(type(value) is dict and value.get('record_type') in ('Source','Artifact'))
        value=contracts.record(value,value['record_type'])
        _need(value['project_id']==task['project_id'],'DENIED')
        _need(value['record_id'] not in by_id,'CONFLICT');by_id[value['record_id']]=value
        if value['record_type']=='Source':
            _need(value['source_kind']=='FILE' and value['repository_revision'] is None,'UNSUPPORTED')
            _need(value['retention']=='METADATA_ONLY' and value['trust_role']=='UNTRUSTED_DATA','DENIED')
            portable_path(value['locator'])
    source_ids=task['source_ids']
    _need(bool(source_ids) and len(source_ids)==len(set(source_ids)),'CONFLICT')
    selected=[]
    for key in sorted(source_ids):
        source=by_id.get(key)
        _need(source is not None and source['record_type']=='Source','INCOMPLETE')
        _need(set(source['parent_source_ids'])<=set(source_ids),'INCOMPLETE')
        selected.append({k:source[k] for k in ('record_id','revision','digest')})
    _acyclic({key:by_id[key]['parent_source_ids'] for key in source_ids})
    _need(acceptance['task_id']==task['record_id'] and acceptance['task_revision']==task['revision'],'DRIFT')
    _need(acceptance['source_set_digest']==identity(selected),'DRIFT')
    ids=[c['check_id'] for c in acceptance['checks']]
    _need(len(ids)==len(set(ids)) and len(task['acceptance_ids'])==len(set(task['acceptance_ids'])) and set(ids)==set(task['acceptance_ids']),'INCOMPLETE')
    for criterion in acceptance['checks']:
        subject=by_id.get(criterion['subject_id'])
        _need(subject is not None and subject['revision']==criterion['subject_revision'],'DRIFT')
        kind=criterion['kind']
        _need(subject['record_type']==('Artifact' if kind=='ARTIFACT_SHA256_EQUALS' else 'Source'))
        if subject['record_type']=='Source':_need(subject['record_id'] in source_ids,'INCOMPLETE')
        else:_need(subject['ownership']=='OWNED','DENIED')
        if kind=='UTF8_LITERAL_PRESENT':
            _need(criterion['literal'] is not None and criterion['expected_digest'] is None)
            _need(subject['encoding']=='UTF-8','UNSUPPORTED')
        else:_need(criterion['literal'] is None and criterion['expected_digest'] is not None)
    artifact=by_id.get(task['acceptance_artifact_id'])
    _need(artifact is not None and artifact['record_type']=='Artifact','INCOMPLETE')
    _need(artifact['digest']==identity(acceptance) and artifact['byte_length']==len(canonical(acceptance)),'DRIFT')
    _need(artifact['media_type']=='application/json','UNSUPPORTED')
    _need(artifact['ownership']=='OWNED' and artifact['retention']=='METADATA_ONLY','DENIED')
    _need(set(artifact['source_ids'])<=set(source_ids),'INCOMPLETE')
    required=set(source_ids)|{task['acceptance_artifact_id']}|{c['subject_id'] for c in acceptance['checks']}
    _need(set(by_id)==required,'INCOMPLETE')
    return dict(task=task,acceptance_artifact=artifact,task_digest=identity(task),acceptance_digest=identity(acceptance),
                source_set_digest=acceptance['source_set_digest'],subject_pins=[
                    dict(record_id=v['record_id'],revision=v['revision'],metadata_digest=identity(v)) for _,v in sorted(by_id.items())],
                preparation='VALID_SUPPLIED_METADATA',checks='NOT_RUN',current_authority='NOT_ADMITTED',
                source_observation='NOT_RUN',storage='NOT_RUN',task_correctness='NOT_RUN')


def prepare_request(arguments,task_json,criteria_json,subjects,*,contracts,request_id,project_id,created_at):
    """In-process argv-data adapter. Does not read stdin, paths, clock or native CLI."""
    _need(type(contracts) is SuppliedContracts)
    _need(type(request_id) is str and re.fullmatch(r'op-[0-9a-f]{32}',request_id) is not None)
    _need(type(project_id) is str and re.fullmatch(r'prj-[0-9a-f]{32}',project_id) is not None);utc(created_at)
    prepared=None;outcome='OK';records=[]
    try:
        _need(type(arguments) is list and len(arguments)<=16 and all(type(v) is str for v in arguments))
        _need(type(task_json) is bytes and type(criteria_json) is bytes)
        if any(v in ('--apply','--run','--activate') for v in arguments):raise ContractError('DENIED')
        _need(arguments[:2]==['task','prepare'],'UNSUPPORTED')
        _need(len(arguments[2:])%2==0)
        options={}
        for flag,value in zip(arguments[2::2],arguments[3::2]):
            _need(flag in ('--input','--criteria') and flag not in options)
            _need(value=='-','DENIED');options[flag]=value
        _need(set(options)=={'--input','--criteria'})
        prepared=prepare_task(strict_json(task_json),strict_json(criteria_json),subjects,contracts=contracts)
        _need(prepared['task']['project_id']==project_id,'DENIED')
        records=[prepared['task'],prepared['acceptance_artifact']]
    except ContractError as error:
        outcome=error.code;prepared=None
    status='PASS' if outcome=='OK' else 'BLOCKED' if outcome in ('DENIED','UNSUPPORTED','INCOMPLETE','UNAVAILABLE') else 'FAIL'
    envelope=dict(record_type='OperationEnvelope',schema_version='1.0',record_id=request_id,project_id=project_id,
                  revision=1,created_at=created_at,operation='task.prepare',outcome=outcome,check_status=status,
                  scope='BP05 supplied metadata preparation only; no actual CLI, source/authority observation, check execution or state effects',
                  exit_code=EXIT_CODES[outcome],record_refs=[v['record_id'] for v in records],diagnostics=[],page=None,
                  records=records,next_cursor=None,data_digest=identity(dict(records=records,page=None,next_cursor=None)))
    if outcome!='OK':envelope['diagnostics']=[dict(code=outcome,scope='task.prepare',message='Supplied task request rejected',
        remedy='Check the closed request, declarations, references and expected identities; no external action was taken',status=status)]
    return contracts.record(envelope,'OperationEnvelope'),prepared
