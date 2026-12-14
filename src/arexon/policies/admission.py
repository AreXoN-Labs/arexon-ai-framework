"""Optional exact-scope host approval/configuration/reference checks.

These pure APIs add no global gate or C02 action and never create Capability or
TrustedOperation grants. Existing trusted DEV work may keep using its existing
host policy directly. Only reviewed host code may construct the issuer and call
issuance methods; Python object encapsulation is not an OS security boundary.
Human names/assurance remain attestations, never cryptographic authentication.
"""
import re
import time

from arexon.contracts.validation import ContractError, canonical, identity, require, strict_json
from arexon.policies import ACTIONS


def _label(value):
    require(type(value) is str and 0 < len(value) <= 256
            and all(ord(char) >= 32 for char in value), 'INVALID_INPUT scope label')
    canonical(value)
    return value


def _digest(value):
    require(type(value) is str and re.fullmatch(r'sha256:[0-9a-f]{64}',value),
            'INVALID_INPUT scope digest')
    return value


def _copy(value):
    return strict_json(canonical(value))


def scoped_intent(*, project_id, actor_id, task_id, action, resource_id,
                  payload_digest, config_digest, policy_digest):
    """Pure exact intent data; hashing or importing it confers no authority."""
    for value in (project_id,actor_id,task_id,resource_id):_label(value)
    require(type(action) is str, 'INVALID_INPUT action')
    require(action in ACTIONS, 'UNSUPPORTED action')
    for value in (payload_digest,config_digest,policy_digest):_digest(value)
    return dict(project_id=project_id,actor_id=actor_id,task_id=task_id,action=action,
                resource_id=resource_id,payload_digest=payload_digest,
                config_digest=config_digest,policy_digest=policy_digest)


def _intent(value):
    canonical(value)
    fields={'project_id','actor_id','task_id','action','resource_id','payload_digest',
            'config_digest','policy_digest'}
    require(type(value) is dict and set(value)==fields, 'INVALID_INPUT intent')
    return scoped_intent(**value)


def intent_key(value):
    value=_intent(value)
    return (value['action'],value['resource_id'],identity(value))


def _keys(values):
    require(type(values) is list and len(values)<=512, 'INVALID_INPUT ceiling list')
    result=[]
    for key in values:
        require(type(key) in (tuple,list) and len(key)==3, 'INVALID_INPUT exact ceiling')
        action,resource,digest=key
        require(type(action) is str and action in ACTIONS, 'UNSUPPORTED ceiling action')
        _label(resource);_digest(digest)
        result.append((action,resource,digest))
    require(len(set(result))==len(result), 'CONFLICT duplicate ceiling')
    return frozenset(result)


def configuration_plan(*, project_id, actor_id, task_id, config_id, source_digest,
                       content_digest, capabilities, config_digest, policy_digest):
    """Read-only discovery record; it cannot activate configuration or issue trust."""
    _digest(source_digest);_digest(content_digest)
    keys=_keys(capabilities)
    details=dict(source_digest=source_digest,content_digest=content_digest,
                 capabilities=[list(key) for key in sorted(keys)])
    intent=scoped_intent(project_id=project_id,actor_id=actor_id,task_id=task_id,
        action='config.trust',resource_id=config_id,payload_digest=identity(details),
        config_digest=config_digest,policy_digest=policy_digest)
    return dict(intent=intent,details=details,trust='NOT_ADMITTED',activation='NOT_PERFORMED')


def _configuration(value):
    canonical(value)
    require(type(value) is dict and set(value)=={'intent','details','trust','activation'},
            'INVALID_INPUT configuration plan')
    intent=_intent(value['intent']);details=value['details']
    require(type(details) is dict and set(details)=={'source_digest','content_digest','capabilities'},
            'INVALID_INPUT configuration details')
    expected=configuration_plan(project_id=intent['project_id'],actor_id=intent['actor_id'],
        task_id=intent['task_id'],config_id=intent['resource_id'],
        config_digest=intent['config_digest'],policy_digest=intent['policy_digest'],**details)
    require(value==expected, 'DRIFT configuration plan')
    return expected


class AdmissionTicket:
    """Nonserializable issuer-owned object identity, not a C02 capability."""
    __slots__=('_host','_serial')

    def __init__(self,host,serial,token):
        require(token is host._mint, 'DENIED ticket constructor')
        object.__setattr__(self,'_host',host);object.__setattr__(self,'_serial',serial)

    def __setattr__(self,name,value):raise TypeError('Admission tickets are immutable')

    def __reduce__(self):raise TypeError('Admission tickets cannot be serialized')
    def __copy__(self):raise TypeError('Admission tickets cannot be copied')
    def __deepcopy__(self,memo):return self.__copy__()


class TrustedAdmissionHost:
    """Reviewed process-local issuer with exact immutable initial resource ceiling.

    The opaque issuer object is supplied by trusted host code, never JSON/config.
    Metadata exported from this instance cannot reconstruct live ticket identity.
    No authentication, secret storage, UI, OS grants, network or filesystem IO is
    performed. The optional trusted clock returns monotonic integer nanoseconds;
    receipt times are relative to this host's creation, not UTC or durable time.
    Instances require external synchronization if shared by threads.
    """

    def __init__(self, *, project_id, actor_id, config_digest, policy_digest,
                 issuer, host_ceiling, clock=None, max_tickets=256):
        _label(project_id);_label(actor_id);_digest(config_digest);_digest(policy_digest)
        require(type(issuer) is object, 'DENIED opaque trusted issuer required')
        require(type(max_tickets) is int and 1<=max_tickets<=512, 'INVALID_INPUT ticket bound')
        self._project,self._actor=project_id,actor_id
        self._config,self._policy=config_digest,policy_digest
        self._issuer,self._mint=issuer,object()
        self._initial=_keys(host_ceiling);self._ceiling=self._initial
        require(clock is None or callable(clock), 'INVALID_INPUT trusted clock')
        self._clock=time.monotonic_ns if clock is None else clock
        self._last=-1;self._origin=None;self._cancelled=False;self._closed=False
        self._maximum=max_tickets;self._serial=0;self._tickets={}
        self._now()

    def __reduce__(self):raise TypeError('Admission hosts cannot be serialized')
    def __copy__(self):raise TypeError('Admission hosts cannot be copied')
    def __deepcopy__(self,memo):return self.__copy__()

    def _now(self):
        require(not self._closed and not self._cancelled, 'DENIED closed admission host')
        try:
            now=self._clock()
        except Exception:
            self._tickets.clear();self._cancelled=True
            raise ContractError('UNAVAILABLE') from None
        if type(now) is not int or now<0:
            self._tickets.clear();self._cancelled=True
            require(False,'INVALID_INPUT monotonic clock')
        if now<self._last:
            self._tickets.clear();self._cancelled=True
            require(False,'DRIFT monotonic clock regressed')
        self._last=now
        if self._origin is None:self._origin=now
        now-=self._origin
        if now>9007199254740991:
            self._tickets.clear();self._cancelled=True
            require(False,'INVALID_INPUT host lifetime')
        expired=[ticket for ticket,record in self._tickets.items() if now>=record['expires_ns']]
        for ticket in expired:self._tickets.pop(ticket)
        return now

    def _issuer_check(self,issuer):
        require(issuer is self._issuer, 'DENIED untrusted issuer')

    def _scope_check(self,value):
        value=_intent(value)
        require((value['project_id'],value['actor_id'])==(self._project,self._actor),
                'DENIED project or actor')
        require((value['config_digest'],value['policy_digest'])==(self._config,self._policy),
                'DRIFT configuration or policy')
        require(intent_key(value) in self._ceiling, 'DENIED current host ceiling')
        return value

    def _issue(self,kind,value,details,ttl_ms,issuer,replace=None):
        self._issuer_check(issuer);now=self._now();value=self._scope_check(value)
        require(type(ttl_ms) is int and 1<=ttl_ms<=600000, 'INVALID_INPUT ticket lifetime')
        if replace is not None:
            require(type(replace) is AdmissionTicket and replace in self._tickets,
                    'DENIED expired replacement ticket')
        require(replace in self._tickets or len(self._tickets)<self._maximum,
                'INCOMPLETE ticket capacity')
        canonical(details)
        record=dict(kind=kind,intent=value,details=_copy(details),issued_ns=now,
                    expires_ns=now+ttl_ms*1000000,scope_digest=identity(value),serial=self._serial+1)
        require(record['expires_ns']<=9007199254740991, 'INVALID_INPUT deadline range')
        size=len(canonical(record))+sum(len(canonical(value))
            for ticket,value in self._tickets.items() if ticket is not replace)
        require(size<=524288,'INCOMPLETE admission metadata capacity')
        if replace is not None:self._tickets.pop(replace)
        self._serial+=1;ticket=AdmissionTicket(self,self._serial,self._mint)
        self._tickets[ticket]=record
        return ticket

    def _check(self,ticket,kind,value):
        self._now()
        require(type(ticket) is AdmissionTicket and ticket in self._tickets
                and ticket._host is self, 'DENIED foreign or revoked ticket')
        record=self._tickets[ticket];value=_intent(value)
        require(ticket._serial==record['serial'],'DENIED altered ticket identity')
        require(record['kind']==kind, 'DENIED ticket purpose')
        if record['intent']!=value:
            self._tickets.pop(ticket)
            require(False,'DRIFT ticket intent')
        self._scope_check(value)
        return record

    def _receipt(self,ticket,record):
        details=_copy(record['details'])
        if record['kind']=='CREDENTIAL_REFERENCE':details['reference_id']='[REDACTED]'
        return dict(ticket_id='admission-'+str(record['serial']),kind=record['kind'],
            project_id=self._project,actor_id=self._actor,scope_digest=record['scope_digest'],
            issued_ns=record['issued_ns'],expires_ns=record['expires_ns'],details=details,
            grants_created=0,authentication='NOT_PERFORMED_BY_FRAMEWORK',
            identity_assurance=details.get('assurance','HOST_CONTEXT_ONLY'),
            authority='RECEIPT_DATA_ONLY',activation='NOT_PERFORMED')

    def approve(self,value, *, issuer,human_identity,assurance,ttl_ms=30000):
        _label(human_identity)
        require(type(assurance) is str and assurance in ('DECLARED','OPERATOR_ATTESTED'),
                'INVALID_INPUT human assurance')
        return self._issue('APPROVAL',value,dict(human_identity=human_identity,
            assurance=assurance),ttl_ms,issuer)

    def check_approval(self,ticket,value):
        return self._receipt(ticket,self._check(ticket,'APPROVAL',value))

    def trust_configuration(self,plan, *, issuer,ttl_ms=30000):
        plan=_configuration(plan)
        require(_keys(plan['details']['capabilities'])<=self._ceiling,
                'DENIED configuration exceeds host ceiling')
        return self._issue('CONFIGURATION',plan['intent'],plan['details'],ttl_ms,issuer)

    def check_configuration(self,ticket,plan):
        try:
            plan=_configuration(plan)
        except ContractError:
            if type(ticket) is AdmissionTicket:self._tickets.pop(ticket,None)
            raise
        return self._receipt(ticket,self._check(ticket,'CONFIGURATION',plan['intent']))

    def register_reference(self,value, *, reference_id,target_id,audience,issuer,
                           ttl_ms=30000,replace=None):
        """Synthetic opaque broker metadata only; no credential value is accepted.

        The intent must already bind the exact reference/target/audience payload.
        A caller still needs the actual broker's independently authorized protocol.
        """
        for item in (reference_id,target_id,audience):_label(item)
        details=dict(reference_id=reference_id,target_id=target_id,audience=audience)
        value=_intent(value)
        require(value['action']=='metadata.read' and value['payload_digest']==identity(details),
                'DRIFT reference intent')
        if replace is not None:
            require(type(replace) is AdmissionTicket,'DENIED replacement ticket type')
            self._check(replace,'CREDENTIAL_REFERENCE',self._tickets.get(replace,{}).get('intent',value))
        return self._issue('CREDENTIAL_REFERENCE',value,details,ttl_ms,issuer,replace=replace)

    def check_reference(self,ticket,value, *, target_id,audience):
        _label(target_id);_label(audience)
        record=self._check(ticket,'CREDENTIAL_REFERENCE',value)
        require((target_id,audience)==(record['details']['target_id'],record['details']['audience']),
                'DENIED reference audience or target')
        # This process-local broker reference is not a secret or a broker grant.
        return dict(reference_id=record['details']['reference_id'],grants_created=0,
                    credential_value=None,authentication='NOT_PERFORMED_BY_FRAMEWORK')

    def revoke(self,ticket, *, issuer):
        self._issuer_check(issuer);self._now()
        require(type(ticket) is AdmissionTicket, 'DENIED ticket type')
        return self._tickets.pop(ticket,None) is not None

    def restrict_ceiling(self,keys, *, issuer):
        self._issuer_check(issuer);self._now();keys=_keys(keys)
        require(keys<=self._ceiling, 'DENIED ceiling cannot widen')
        self._ceiling=keys
        removed=[ticket for ticket,value in self._tickets.items()
                 if intent_key(value['intent']) not in keys
                 or (value['kind']=='CONFIGURATION' and not _keys(value['details']['capabilities'])<=keys)]
        for ticket in removed:self._tickets.pop(ticket)
        return len(removed)

    def change_context(self, *, config_digest,policy_digest,issuer):
        self._issuer_check(issuer);self._now();_digest(config_digest);_digest(policy_digest)
        if (config_digest,policy_digest)!=(self._config,self._policy):
            self._tickets.clear();self._config,self._policy=config_digest,policy_digest

    def export_receipts(self):
        self._now()
        result=[self._receipt(ticket,record) for ticket,record in self._tickets.items()]
        canonical(result)
        return result

    def cancel(self):
        self._tickets.clear();self._cancelled=True

    def close(self):
        self._tickets.clear();self._closed=True
