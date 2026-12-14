"""Pinned project-owned schemas for memory-only BP05 authoring, not authority.

Trusted setup supplies exact schema bytes. No file discovery, external schema
resolution, version fallback or registry IO is performed by this validator.
"""
import hashlib
from arexon.contracts.validation import ContractError, canonical, strict_json, schema_check, validate_record, check

PINS={
    'contracts.schema.json':'14291772c7bdd416ad700eaf8726da6e0516b5fe1b23467430a0a9a9362b521f',
    'acceptance-plan.schema.json':'477c67765f82fc2c5f6eecc372473798f6b809bd13f52539722370b3b44773c1',
    'reader-manifest.schema.json':'fa1442e5b71a9f2d52a99417e389a9f5eef9bbf4a1ee63bf59fc270f8b964634',
}


class SuppliedContracts:
    """Fixed schema checker; a validation result never admits a source or action."""
    __slots__=('_schemas',)

    def __init__(self,documents):
        if type(documents) is not dict or any(type(k) is not str for k in documents) or set(documents)!=set(PINS):raise ContractError()
        schemas={}
        for name,pin in PINS.items():
            raw=documents[name]
            if type(raw) is not bytes or len(raw)>262144 or hashlib.sha256(raw).hexdigest()!=pin:raise ContractError('DRIFT')
            value=strict_json(raw);schemas[value['$id']]=value
        for value in schemas.values():schema_check(value,schemas)
        self._schemas=schemas

    def __reduce__(self):raise TypeError('Reconstruct schema checks from pinned bytes')

    def record(self,value,kind):
        value=strict_json(canonical(value))
        if type(kind) is not str or kind not in self._schemas['urn:arexon:contracts:1.0']['$defs']:raise ContractError('UNSUPPORTED')
        if type(value) is not dict or value.get('record_type')!=kind:raise ContractError()
        if value.get('schema_version')!='1.0':raise ContractError('UNSUPPORTED')
        validate_record(value,self._schemas)
        return value

    def sidecar(self,value,kind):
        value=strict_json(canonical(value))
        if type(kind) is not str or kind not in ('AcceptancePlan','ReaderManifest'):raise ContractError('UNSUPPORTED')
        key='urn:arexon:'+('acceptance-plan' if kind=='AcceptancePlan' else 'reader-manifest')+':1.0'
        root=self._schemas[key];check(value,root['$defs'][kind],root,self._schemas)
        return value
