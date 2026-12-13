"""C03 declared synthetic hierarchy, not native discovery or model delivery."""
import hashlib
from dataclasses import dataclass
from pathlib import PurePosixPath
from arexon.contracts.validation import ContractError, canonical, identity, strict_json, validate_record
from arexon.readers.inventory import inventory
from arexon.readers.snapshot import snapshot

ROLES={'HOST':0,'OWNER':1,'PROJECT':2,'PACKAGE':3,'RETRIEVED':4,'UNRESOLVED':5}


@dataclass(frozen=True)
class DiscoveryResult:
    scope_digest: str
    status: str
    ordered_source_ids: tuple
    entries: tuple
    exclusions: tuple
    duplicates: tuple
    aliases: tuple
    issues: tuple
    delivery: str = 'NOT_RUN'
    application: str = 'NOT_RUN'


class HierarchyProfile:
    """Only admitted host code constructs this descriptor, never retrieved Markdown.

    expected_sources is the complete explicit synthetic universe. Assignment tuples:
    (source_id, logical_scope, host-observed authority, required). No page/Instruction
    records are manufactured before BP05. Native profile qualification is separate.
    """
    def __init__(self, *, adapter, expected_sources, assignments, order,
                 effective_scope_known, candidate_names=('AGENTS.md',), label='synthetic'):
        validate_record(adapter)
        if adapter['record_type']!='AdapterCapabilities' or adapter['mode']!='INERT_HANDOFF':raise ContractError('UNSUPPORTED')
        if type(effective_scope_known) is not bool:raise ContractError()
        sources=list(expected_sources);ids=[]
        for source in sources:
            validate_record(source)
            if source['record_type']!='Source' or source['project_id']!=adapter['project_id']:raise ContractError('DENIED')
            ids.append(source['record_id'])
        if len(set(ids))!=len(ids) or len(sources)>1000:raise ContractError('CONFLICT')
        assignments=[list(v) for v in assignments];order=list(order);names=list(candidate_names)
        if len(assignments)!=len(ids) or len(set(order))!=len(order) or set(order)!=set(ids):raise ContractError('INCOMPLETE')
        seen=set()
        for entry in assignments:
            if len(entry)!=4:raise ContractError()
            key,scope,role,required=entry
            if key not in ids or key in seen:raise ContractError('CONFLICT')
            if type(scope) is not str or not scope or len(scope)>128 or any(ord(c)<32 for c in scope) or role not in ROLES or type(required) is not bool:raise ContractError()
            seen.add(key)
        if not names or any(type(n) is not str or '/' in n or '\\' in n or not n for n in names):raise ContractError()
        self._data=canonical(dict(adapter=adapter,sources=sources,assignments=assignments,order=order,
                                  effective_scope_known=effective_scope_known,candidate_names=names,label=label))
    @property
    def effective_scope_known(self):return strict_json(self._data)['effective_scope_known']
    @property
    def scope_digest(self):return 'sha256:'+hashlib.sha256(self._data).hexdigest()


def discover(operation, metadata_capability, profile, source_capabilities):
    if type(profile) is not HierarchyProfile:raise ContractError('DENIED')
    data=strict_json(profile._data);scope=profile.scope_digest
    if data['adapter']['project_id']!=operation.project['project_id']:raise ContractError('DENIED')
    if data['adapter']['effective_config_digest']!=operation.config_digest:raise ContractError('DRIFT')
    observed=inventory(operation,metadata_capability,scope)
    files=observed.files
    sources={s['record_id']:s for s in data['sources']};assign={e[0]:e for e in data['assignments']}
    if set(source_capabilities)!=set(sources):raise ContractError('INCOMPLETE')
    actual={p for p,_ in files if PurePosixPath(p).name in data['candidate_names']}
    declared={s['locator'] for s in sources.values()}
    if actual!=declared:raise ContractError('INCOMPLETE')
    entries=[];excluded=[(p,'NON_CANDIDATE_FILENAME') for p,_ in files if PurePosixPath(p).name not in data['candidate_names']];duplicates={};locators={};issues=[]
    for key in data['order']:
        source=sources[key]
        if PurePosixPath(source['locator']).name not in data['candidate_names']:raise ContractError('DENIED')
        current=snapshot(operation,source_capabilities[key],source)
        _,scope_id,role,required=assign[key]
        entries.append((key,current['locator'],current['digest'],scope_id,role,required))
        if current['byte_length']==0:excluded.append((key,'EMPTY_SOURCE_NO_PAGE'))
        duplicates.setdefault(current['digest'],[]).append(key)
        locators.setdefault(current['locator'].casefold(),[]).append(key)
        if role=='UNRESOLVED':issues.append('UNRESOLVED_AUTHORITY')
    aliases=tuple(tuple(v) for _,v in sorted(locators.items()) if len(v)>1)
    if aliases:issues.append('LOCATOR_ALIAS_CONFLICT')
    ranks=[ROLES[e[4]] for e in entries]
    if ranks!=sorted(ranks):issues.append('AUTHORITY_ORDER_CONFLICT')
    if not data['effective_scope_known']:issues.append('EFFECTIVE_OVERRIDES_UNKNOWN')
    # Same-scope sources with distinct bytes need an explicit ordering/override decision.
    scopes={}
    for e in entries:
        key=(e[3],e[4])
        if key in scopes and scopes[key]!=e[2]:issues.append('SCOPE_CONTENT_CONFLICT')
        scopes[key]=e[2]
    if inventory(operation,metadata_capability,scope)!=observed:raise ContractError('DRIFT')
    status='INCOMPLETE' if issues else 'PASS'
    return DiscoveryResult(scope,status,tuple(data['order']) if not issues else (),tuple(entries),tuple(excluded),
                           tuple(tuple(v) for _,v in sorted(duplicates.items()) if len(v)>1),aliases,tuple(sorted(set(issues))))
