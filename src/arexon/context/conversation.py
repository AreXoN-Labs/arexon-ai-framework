"""Opt-in explicit transcript history, separate from workflow or live authority.

No ambient session discovery, client log mining, inference, source execution or
automatic replay. Source pins describe historical provenance, not current rights.
"""
from pathlib import Path
import hashlib
import uuid

from arexon.context.compaction import _FIELDS, _ROLES, _name, _pin, _hash
from arexon.context.memory import ProjectMemory
from arexon.context.workspace_memory import WorkspaceMemory
from arexon.contracts.validation import canonical, identity, require, strict_json, validate_record
from arexon.workflows.operations import Change, OwnedChanges

_LIMIT=1048576
_FORMAT='arexon-conversation-history-1'
_FIELDS_PAYLOAD={'format','project_id','permission_scope','owner','root_binding',
                 'session_id','generation','messages','batches','restoration_scope'}


def _digest(raw):return 'sha256:'+hashlib.sha256(raw).hexdigest()


def _messages(rows, project):
    require(type(rows) is list and 1<=len(rows)<=1000,'INVALID_INPUT history messages')
    seen=set();size=0
    for row in rows:
        require(type(row) is dict and set(row)==_FIELDS,'INVALID_INPUT history message')
        require(_name(row['id']) and row['id'] not in seen and row['project_id']==project,
                'DENIED history message identity or project')
        seen.add(row['id'])
        require(type(row['role']) is str and row['role'] in _ROLES and
                type(row['text']) is str and len(row['text'])<=65536,
                'INVALID_INPUT history text or role')
        require(type(row['mandatory']) is bool and type(row['active_constraint']) is bool,
                'INVALID_INPUT history flags')
        require(row['tool_call_id'] is None or _name(row['tool_call_id']) and
                row['role'] in ('ASSISTANT','TOOL'),'INVALID_INPUT history tool identity')
        pins=row['source_pins']
        require(type(pins) is list and len(pins)<=128,'INVALID_INPUT history provenance')
        ids=set()
        for pin in pins:
            _pin(pin);require(pin['source_id'] not in ids,'CONFLICT duplicate history provenance')
            ids.add(pin['source_id'])
        raw=canonical(row)
        require(len(row['text'].encode('utf-8'))<=65536,'INCOMPLETE history text limit')
        size+=len(raw);require(size<=_LIMIT,'INCOMPLETE history bytes')


def _client(value):
    require(type(value) is dict and set(value)=={'name','version'} and
            all(type(value[key]) is str and 0<len(value[key])<=128 and
                all(32<=ord(ch)<127 for ch in value[key]) for key in value),
            'INVALID_INPUT history client version')


def _tool_sequence(messages):
    calls={};results={};complete=True
    for index,row in enumerate(messages):
        key=row['tool_call_id']
        if key is None:
            if row['role']=='TOOL':complete=False
            continue
        target=results if row['role']=='TOOL' else calls
        if key in target:complete=False
        target[key]=index
    return 'COMPLETE' if complete and set(calls)==set(results) and all(calls[key]<results[key] for key in calls) else 'INCOMPLETE'


class ConversationHistory:
    """Append-only explicit original messages in an existing host-owned root.

    Reopening requires the same C02 project, storage inode, owner and scope. JSON
    cannot create this host admission. Cooperative trusted writers use an expected
    digest; standard platform permissions and OwnedChanges limitations apply.
    """
    def __init__(self, project, state_root, *, owner, permission_scope):
        validate_record(project);require(project['record_type']=='Project','INVALID_INPUT project')
        ProjectMemory(project['project_id'],permission_scope)  # Existing C02 scope validator.
        require(_name(owner) and len(owner)<=96,'INVALID_INPUT history owner')
        self._project=strict_json(canonical(project));self._project_bytes=canonical(project)
        self.state_root=Path(state_root)
        require(self.state_root.is_absolute(),'INVALID_INPUT absolute history root')
        self.owner,self.permission_scope=owner,permission_scope
        with OwnedChanges(str(self.state_root),owner) as manager:self._root_id=manager._root_id
        self._binding=identity(dict(project_id=project['project_id'],root_id=project['root_id'],
            instance_id=project['origin_instance_id'],storage_root=list(self._root_id),
            owner=owner,permission_scope=permission_scope))
        self._host=(str(self.state_root),owner,permission_scope)

    def __reduce__(self):raise TypeError('History hosts cannot serialize authority')

    @staticmethod
    def filename(session_id):
        require(_name(session_id),'INVALID_INPUT stable session identity')
        return 'conversation-'+identity(session_id).split(':')[1]+'.json'

    def _manager(self, *, on_event=None):
        require(canonical(self._project)==self._project_bytes and
                self._host==(str(self.state_root),self.owner,self.permission_scope),
                'DENIED changed history host scope')
        manager=OwnedChanges(str(self.state_root),self.owner,max_bytes=2*_LIMIT,on_event=on_event)
        try:require(manager._root_id==self._root_id,'DENIED changed history root')
        except BaseException:
            manager.close();raise
        return manager

    def _decode(self, raw, session_id):
        require(type(raw) is bytes and 0<len(raw)<=_LIMIT,'INCOMPLETE unavailable history bytes')
        value=strict_json(raw)
        require(type(value) is dict and set(value)=={'payload','checksum'},'INVALID_INPUT history envelope')
        payload=value['payload']
        require(type(payload) is dict and set(payload)==_FIELDS_PAYLOAD,'INVALID_INPUT history payload')
        require(value['checksum']==identity(payload),'DRIFT history checksum')
        require(payload['format']==_FORMAT and payload['restoration_scope']=='TRANSCRIPT',
                'UNSUPPORTED history restoration claims')
        require((payload['project_id'],payload['owner'],payload['permission_scope'],payload['root_binding'],payload['session_id'])==
                (self._project['project_id'],self.owner,self.permission_scope,self._binding,session_id),
                'DENIED history binding')
        require(type(payload['generation']) is int and 1<=payload['generation']<=9007199254740991,
                'INVALID_INPUT history generation')
        _messages(payload['messages'],self._project['project_id'])
        batches=payload['batches'];require(type(batches) is list and 1<=len(batches)<=1000,'INVALID_INPUT history batches')
        offset=0
        for row in batches:
            require(type(row) is dict and set(row)=={'start','count','provenance','client'},'INVALID_INPUT history batch')
            require(type(row['start']) is int and row['start']==offset and
                    type(row['count']) is int and 1<=row['count']<=1000,'INVALID_INPUT history batch ordering')
            _pin(row['provenance']);_client(row['client']);offset+=row['count']
        require(offset==len(payload['messages']),'INCOMPLETE history batch coverage')
        return payload

    def load(self, session_id, *, expected_digest=None):
        path=self.filename(session_id)
        require(expected_digest is None or _hash(expected_digest),'INVALID_INPUT expected history digest')
        with self._manager() as manager:raw=manager._observe(path)
        require(raw is not None,'UNAVAILABLE explicit history session')
        payload=self._decode(raw,session_id)
        require(expected_digest is None or _digest(raw)==expected_digest,'DRIFT expected history version')
        return dict(session_id=session_id,project_id=payload['project_id'],generation=payload['generation'],
            messages=payload['messages'],batches=payload['batches'],digest=_digest(raw),
            tool_sequence=_tool_sequence(payload['messages']),restoration_scope='TRANSCRIPT',
            source_freshness='HISTORICAL_NOT_REACQUIRED',instruction_authority='HISTORICAL_CONTENT_ONLY',
            grants_restored=False,workflow_restored=False,external_effects_restored=False,
            automatic_replay=False,write_acknowledgement='NOT_INFERRED_FROM_READABLE_BYTES')

    def append(self, session_id, messages, *, provenance, client, expected_digest=None,on_event=None):
        path=self.filename(session_id);_messages(messages,self._project['project_id']);_pin(provenance);_client(client)
        require(expected_digest is None or _hash(expected_digest),'INVALID_INPUT expected history digest')
        with self._manager(on_event=on_event) as manager:
            before=manager._observe(path)
            if before is None:
                require(expected_digest is None,'DRIFT missing history version')
                previous=[];batches=[];generation=0
            else:
                previous_payload=self._decode(before,session_id)
                require(expected_digest is not None and _digest(before)==expected_digest,
                        'CONFLICT expected history version required')
                previous=previous_payload['messages'];batches=previous_payload['batches'];generation=previous_payload['generation']
            require(generation<9007199254740991,'INCOMPLETE history generation limit')
            combined=previous+strict_json(canonical(messages));_messages(combined,self._project['project_id'])
            payload=dict(format=_FORMAT,project_id=self._project['project_id'],permission_scope=self.permission_scope,
                owner=self.owner,root_binding=self._binding,session_id=session_id,generation=generation+1,
                messages=combined,batches=batches+[dict(start=len(previous),count=len(messages),
                    provenance=strict_json(canonical(provenance)),client=strict_json(canonical(client)))],restoration_scope='TRANSCRIPT')
            raw=canonical(dict(payload=payload,checksum=identity(payload)))
            require(len(raw)<=_LIMIT,'INCOMPLETE history snapshot limit')
            operation_id='history-'+uuid.uuid4().hex
            plan=manager.plan(operation_id,[Change(path,before,raw)])
            receipt=manager.apply(plan)
            if receipt['status']!='APPLIED':
                return dict(status='PARTIAL',operation_id=operation_id,effects='UNKNOWN_RECONCILE_REQUIRED',automatic_replay=False)
            require(manager._observe(path)==raw,'DRIFT history publication')
            retention='PRUNED_VERIFIED_COMPLETED_JOURNAL'
            try:WorkspaceMemory._prune_completed(manager,operation_id,receipt)
            except (OSError,ValueError):retention='RETAINED_REQUIRES_REVIEW'
        return dict(status='SAVED',session_id=session_id,generation=generation+1,digest=_digest(raw),
            automatic_replay=False,journal_retention=retention,atomicity='PER_FILE_ONLY',
            power_loss_qualification='NOT_RUN',restoration_scope='TRANSCRIPT')
