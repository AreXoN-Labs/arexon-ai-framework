"""C07 exact record dependencies; operation/actor/root IDs are not record grants."""
import re
from arexon.contracts.validation import ContractError

# Frozen1.0 fields with record dependencies, including nested resource/actor refs.
# Opaque operation/parent_operation/source_event/root/instance/client/resource IDs
# are deliberately absent. Criterion/requirement IDs are not record identities.
REFERENCE_FIELDS=frozenset(('task_ids','history_artifact_id','session_id','source_ids',
    'prerequisite_ids','dependencies','acceptance_artifact_id','source_id','authority_observation_id',
    'manifest_artifact_id','parent_source_ids','extension_id','instruction_source_ids',
    'skill_ids','context_plan_id','artifact_id','provenance_source_ids','dependency_ids',
    'notice_source_ids','task_id','artifact_ids','verification_id','expected_artifact_ids',
    'observed_artifact_ids','subject_ids','previous_event_id','record_refs',
    'required_instruction_ids','selected_skill_ids','selected_agent_ids',
    'parent_reservation_id','verified_evidence_ids','payload_artifact_id','evidence_ids','supersedes_id'))
RECORD_ID=re.compile('(prj|ses|tsk|ins|src|art|skl|agt|ext|per|wfl|chk|evi|tst|tok|aud|op|ctx|bud|cac|ver|adp|rcp|dec)-[0-9a-f]{32}')


def references(record):
    result=set()
    def walk(value,key=''):
        if isinstance(value,dict):
            for k,v in value.items():walk(v,k)
        elif isinstance(value,list):
            for v in value:walk(v,key)
        elif key in REFERENCE_FIELDS and type(value) is str:
            if RECORD_ID.fullmatch(value):result.add(value)
            elif key=='record_refs':raise ContractError('INCOMPLETE')
    walk(record)
    return result
