"""BP05 supplied initial Instruction preview; no source acquisition/state/transport."""
from arexon.contracts.supplied import SuppliedContracts
from arexon.contracts.validation import ContractError,canonical,identity
from arexon.policies import portable_path
from arexon.readers.pages import PreparedPages,MAX_SOURCE_BYTES


def _need(value,code='INVALID_INPUT'):
    if not value:raise ContractError(code)


def validate_instruction_preview(raw,source,instruction,artifact,manifest,*,contracts,
                                 expected_scope,current_scope,source_limit=MAX_SOURCE_BYTES):
    """Check exact supplied record edges/bytes, retaining unknown observation levels.

    Source observation fields are imported declarations, never same-handle evidence.
    No initial preview may inherit a receipt, authority, active coverage or storage.
    """
    _need(type(contracts) is SuppliedContracts)
    source=contracts.record(source,'Source');instruction=contracts.record(instruction,'Instruction')
    artifact=contracts.record(artifact,'Artifact');manifest=contracts.sidecar(manifest,'ReaderManifest')
    _need(source['source_kind']=='FILE' and source['repository_revision'] is None and source['encoding']=='UTF-8','UNSUPPORTED')
    _need(source['retention']=='METADATA_ONLY' and source['trust_role']=='UNTRUSTED_DATA','DENIED')
    portable_path(source['locator'])
    _need(instruction['project_id']==artifact['project_id']==source['project_id'],'DENIED')
    _need(instruction['revision']==artifact['revision']==1,'UNSUPPORTED')
    _need(instruction['authority_role']=='UNRESOLVED' and instruction['authority_observation_id'] is None,'DENIED')
    _need(not instruction['program_read'] and instruction['emitted_count']==0 and
          instruction['client_delivery']=='UNAVAILABLE' and instruction['active_coverage']=='UNKNOWN' and
          instruction['application']=='NOT_CHECKED','DENIED')
    _need(instruction['source_id']==manifest['source_id']==source['record_id'] and
          manifest['source_revision']==source['revision'] and manifest['source_digest']==source['digest'] and
          manifest['source_byte_length']==source['byte_length'],'DRIFT')
    _need(instruction['scope_id']==expected_scope,'DRIFT')
    pin=identity(manifest)
    _need(instruction['plan_digest']==artifact['digest']==pin and
          instruction['manifest_artifact_id']==artifact['record_id'] and
          instruction['page_count']==len(manifest['pages']) and instruction['page_bytes']==manifest['page_bytes'],'DRIFT')
    _need(artifact['byte_length']==len(canonical(manifest)) and artifact['source_ids']==[source['record_id']],'DRIFT')
    _need(artifact['media_type']=='application/json','UNSUPPORTED')
    _need(artifact['ownership']=='OWNED' and artifact['retention']=='METADATA_ONLY' and
          artifact['publication_state']=='TEMPORARY','DENIED')
    PreparedPages(raw,manifest,expected_plan=pin,expected_scope=expected_scope,current_scope=current_scope,source_limit=source_limit)
    return dict(preview_status='VALID_SUPPLIED_METADATA_AND_BYTES',instruction=instruction,manifest_artifact=artifact,
                manifest=manifest,source_metadata_digest=identity(source),scope_key=expected_scope,
                integrity='MATCHES_SUPPLIED_BYTES',source_acquisition='NOT_RUN',authority='NOT_ADMITTED',
                storage='NOT_RUN',sink_receipt='NOT_OBSERVED',client_delivery='UNKNOWN',active_coverage='UNKNOWN',application='NOT_RUN')
