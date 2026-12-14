"""Conservative caller-owned history views; no semantic summary or token estimate.

Originals are returned as checksummed archive bytes. The host owns retention and
live source admission; these data structures grant no access or execution rights.
"""
import hashlib
import re
from copy import deepcopy
from arexon.contracts.validation import canonical,strict_json
_FIELDS={'id','project_id','role','text','mandatory','active_constraint','tool_call_id','source_pins'}
_ROLES={'SYSTEM','DEVELOPER','USER','ASSISTANT','TOOL'}

def _need(value):
    if not value:raise ValueError('Invalid or stale supplied history')

def _name(value):return type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}',value)

def _hash(value):return type(value) is str and re.fullmatch(r'sha256:[0-9a-f]{64}',value)

def _pin(value):
    _need(type(value) is dict and set(value)=={'source_id','revision','digest'})
    _need(_name(value['source_id']) and type(value['revision']) is int and 1<=value['revision']<=9007199254740991 and _hash(value['digest']))
    return value

def compact_history(messages,*,project_id,current_scope,byte_limit,retain_last=2,current_sources=()):
    """Keep every user/system rule, explicit constraint, citation and tool pair.

    Only older ordinary assistant prose may be omitted. This does not classify
    natural language or compact the client's live conversation automatically.
    No output context is offered when required content cannot fit the byte limit.
    """
    _need(_name(project_id) and _hash(current_scope))
    _need(type(messages) is list and 1<=len(messages)<=1000)
    _need(type(byte_limit) is int and 1<=byte_limit<=1048576 and type(retain_last) is int and 0<=retain_last<=1000)
    _need(type(current_sources) in (tuple,list) and len(current_sources)<=1000)
    pins={}
    for value in current_sources:
        value=_pin(value);_need(value['source_id'] not in pins);pins[value['source_id']]=value
    original=canonical(dict(format_version='history-originals-v1',project_id=project_id,scope=current_scope,messages=messages))
    _need(len(original)<=1048576)
    copied=deepcopy(messages);seen=set();calls={};results={};required=set();reasons=[]
    for ordinal,row in enumerate(copied):
        _need(type(row) is dict and set(row)==_FIELDS)
        _need(_name(row['id']) and row['id'] not in seen and row['project_id']==project_id);seen.add(row['id'])
        _need(type(row['role']) is str and row['role'] in _ROLES and type(row['text']) is str and len(row['text'].encode())<=65536)
        _need(type(row['mandatory']) is bool and type(row['active_constraint']) is bool)
        refs=row['source_pins'];_need(type(refs) is list and len(refs)<=128)
        used=set()
        for ref in refs:
            _pin(ref);_need(ref['source_id'] not in used and pins.get(ref['source_id'])==ref);used.add(ref['source_id'])
        if row['role'] in ('SYSTEM','DEVELOPER','USER','TOOL') or row['mandatory'] or row['active_constraint'] or refs:required.add(ordinal)
        key=row['tool_call_id']
        if key is not None:
            _need(_name(key) and row['role'] in ('ASSISTANT','TOOL'));required.add(ordinal)
            target=results if row['role']=='TOOL' else calls
            _need(key not in target);target[key]=ordinal
        elif row['role']=='TOOL':reasons.append('TOOL_RESULT_WITHOUT_CALL_ID')
    if set(calls)!=set(results) or any(calls[k]>=results[k] for k in set(calls)&set(results)):reasons.append('INCOMPLETE_OR_REORDERED_TOOL_PAIR')
    required.update(range(max(0,len(copied)-retain_last),len(copied)))
    selected=[row for i,row in enumerate(copied) if i in required];body=canonical(selected)
    identity_body=dict(version='conservative-history-v1',project=project_id,scope=current_scope,source_pins=sorted(pins.values(),key=lambda x:x['source_id']),original_sha256=hashlib.sha256(original).hexdigest(),byte_limit=byte_limit,retain_last=retain_last)
    context_key='sha256:'+hashlib.sha256(canonical(identity_body)).hexdigest()
    status='INCOMPLETE' if reasons else 'BLOCKED' if len(body)>byte_limit else 'READY'
    if len(body)>byte_limit:reasons.append('REQUIRED_CONTEXT_EXCEEDS_BYTE_LIMIT')
    return dict(status=status,messages=selected if status=='READY' else None,archive=original,archive_digest='sha256:'+hashlib.sha256(original).hexdigest(),archive_durability='CALLER_MANAGED_BYTES',context_key=context_key,source_messages=len(copied),retained_messages=len(selected),omitted_ids=[row['id'] for i,row in enumerate(copied) if i not in required],context_payload_bytes=len(body),original_payload_bytes=len(canonical(copied)),reasons=reasons,actual_token_savings=None,scope='SUPPLIED_HISTORY_ONLY_NOT_LIVE_CLIENT_COMPACTION')
