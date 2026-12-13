"""C04 inert portable metadata intake. No installer, executor or remote resolver."""
import re
from dataclasses import dataclass
from arexon.contracts.validation import ContractError, canonical, identity, strict_json, validate_record
from arexon.readers.inventory import inventory
from arexon.readers.snapshot import snapshot

KINDS=('extensions','artifacts','skills','agents','sources')
TYPES=dict(extensions='Extension',artifacts='Artifact',skills='Skill',agents='Agent',sources='Source')


def metadata_records(records, kind):
    if type(records) is not list or len(records)>1000:raise ContractError()
    ids=set();names=set();projects=set()
    for value in records:
        validate_record(value)
        if value['record_type']!=kind:raise ContractError()
        if value['record_id'] in ids or value['name'] in names:raise ContractError('CONFLICT')
        ids.add(value['record_id']);names.add(value['name']);projects.add(value['project_id'])
        if len(projects)>1:raise ContractError('DENIED')
        if kind=='Skill' and value['activation'] not in ('DECLARED','SELECTED','DISABLED'):raise ContractError('DENIED')
        if kind=='Agent' and (value['launch_state']!='METADATA_ONLY' or value['context_plan_id'] is not None):raise ContractError('DENIED')
    return sorted(records,key=lambda r:(r['name'],r['record_id']))


def scope_digest(catalog):
    return identity(catalog)


@dataclass(frozen=True)
class BundlePlan:
    scope_digest: str
    pins: tuple
    selected_skill_ids: tuple
    selected_agent_ids: tuple
    resource_source_ids: tuple
    instructions_loaded: int = 0
    execution: str = 'UNSUPPORTED'
    admission: str = 'METADATA_ONLY'


def _acyclic(graph):
    # Kahn traversal is order-independent and uses no Python recursion.
    keys=set(graph)
    remaining={key:len(edges) for key,edges in graph.items()};parents={key:[] for key in graph}
    for key,edges in graph.items():
        if len(set(edges))!=len(edges) or not set(edges)<=keys:raise ContractError('CONFLICT')
        for dependency in edges:parents[dependency].append(key)
    ready=[key for key,count in remaining.items() if count==0];visited=0
    while ready:
        key=ready.pop();visited+=1
        for parent in parents[key]:
            remaining[parent]-=1
            if remaining[parent]==0:ready.append(parent)
    if visited!=len(graph):raise ContractError('CONFLICT')


def _closure(graph, selected):
    result=set(selected);pending=list(selected)
    while pending:
        key=pending.pop()
        for dependency in graph[key]:
            if dependency not in result:result.add(dependency);pending.append(dependency)
    return result


def plan(operation, metadata_capability, catalog, source_capabilities, *, admitted_rights=(),
         selected_skill_ids=(), selected_agent_ids=()):
    """Host-authenticated exact rights witness tuples: (artifact_digest, license).

    This is metadata inspection for independently reviewed original bundles only.
    A license claim/visibility never supplies rights; execution always unsupported.
    No general SPDX resolver/redistribution clearance is provided by this method.
    """
    canonical(catalog)
    if type(catalog) is not dict or set(catalog)!=set(KINDS):raise ContractError()
    scope=scope_digest(catalog);operation.require(metadata_capability,'metadata.read',operation.project['root_id'],scope)
    records={};all_ids=set()
    for group in KINDS:
        if type(catalog[group]) is not list or len(catalog[group])>1000:raise ContractError()
        records[group]={}
        for record in catalog[group]:
            validate_record(record)
            if record['record_type']!=TYPES[group] or record['project_id']!=operation.project['project_id']:raise ContractError('DENIED')
            key=record['record_id']
            if key in all_ids:raise ContractError('CONFLICT')
            all_ids.add(key);records[group][key]=record
    metadata_records(catalog['skills'],'Skill');metadata_records(catalog['agents'],'Agent')
    artifacts=records['artifacts'];sources=records['sources'];extensions=records['extensions'];skills=records['skills'];agents=records['agents']
    if set(source_capabilities)!=set(sources):raise ContractError('INCOMPLETE')
    rights=frozenset(admitted_rights);resources={};owners={};aliases=set();names=set();used_artifacts=set()
    for extension in extensions.values():
        key=(extension['namespace'],extension['name'])
        if key in names:raise ContractError('CONFLICT')
        names.add(key)
        version=extension['version']
        if re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?',version) is None:raise ContractError()
        if '-' in version:
            if any(p.isdigit() and len(p)>1 and p[0]=='0' for p in version.split('-',1)[1].split('.')):raise ContractError()
        artifact=artifacts.get(extension['artifact_id'])
        if artifact is None or artifact['digest']!=identity(extension) or artifact['byte_length']!=len(canonical(extension)):raise ContractError('DRIFT')
        if artifact['record_id'] in used_artifacts:raise ContractError('CONFLICT')
        used_artifacts.add(artifact['record_id'])
        if extension['license_expression']!='MIT' or (artifact['digest'],'MIT') not in rights:raise ContractError('DENIED')
        if extension['executable_entry'] is not None or 'EXECUTABLE' in extension['resource_kinds']:raise ContractError('UNSUPPORTED')
        if set(extension['resource_kinds'])!=set(r['kind'] for r in extension['resources']):raise ContractError()
        if not set(extension['provenance_source_ids']+extension['notice_source_ids'])<=set(sources):raise ContractError('INCOMPLETE')
        for resource in extension['resources']:
            path=resource['path']
            if path in resources or path.casefold() in aliases:raise ContractError('CONFLICT')
            if resource['kind']=='EXECUTABLE':raise ContractError('UNSUPPORTED')
            if path.rsplit('.',1)[-1].lower() not in ('md','txt','json','toml'):raise ContractError('UNSUPPORTED')
            resources[path]=resource;owners[path]=extension['record_id'];aliases.add(path.casefold())
    if set(artifacts)!=used_artifacts:raise ContractError('INCOMPLETE')
    _acyclic({k:v['dependency_ids'] for k,v in extensions.items()})
    _acyclic({k:v['dependencies'] for k,v in skills.items()})
    paths={s['locator']:s for s in sources.values()}
    if len(paths)!=len(sources) or set(paths)!=set(resources):raise ContractError('INCOMPLETE')
    observed=inventory(operation,metadata_capability,scope)
    actual=observed.files
    if {p for p,_ in actual}!=set(resources):raise ContractError('INCOMPLETE')
    if any(executable for _,executable in actual):raise ContractError('DENIED')
    for path in sorted(resources):
        source=paths[path];resource=resources[path]
        if source['digest']!=resource['digest'] or source['byte_length']!=resource['byte_length']:raise ContractError('DRIFT')
        snapshot(operation,source_capabilities[source['record_id']],source)
    for skill in skills.values():
        if skill['extension_id'] not in extensions or not set(skill['instruction_source_ids'])<=set(sources):raise ContractError('INCOMPLETE')
        if any(resources[sources[key]['locator']]['kind']=='DATA' for key in skill['instruction_source_ids']):raise ContractError('DENIED')
    for agent in agents.values():
        if agent['extension_id'] not in extensions or not set(agent['skill_ids'])<=set(skills):raise ContractError('INCOMPLETE')
    selected_skills=set(selected_skill_ids);selected_agents=set(selected_agent_ids)
    if len(selected_skills)!=len(selected_skill_ids) or len(selected_agents)!=len(selected_agent_ids):raise ContractError('CONFLICT')
    if not selected_skills<=set(skills) or not selected_agents<=set(agents):raise ContractError('INCOMPLETE')
    for key in selected_agents:selected_skills.update(agents[key]['skill_ids'])
    selected_skills=_closure({k:v['dependencies'] for k,v in skills.items()},selected_skills)
    selected_extensions={skills[key]['extension_id'] for key in selected_skills}|{agents[key]['extension_id'] for key in selected_agents}
    selected_sources={s for key in selected_skills for s in skills[key]['instruction_source_ids']}
    selected_extensions.update(owners[sources[key]['locator']] for key in selected_sources)
    selected_extensions=_closure({k:v['dependency_ids'] for k,v in extensions.items()},selected_extensions)
    if inventory(operation,metadata_capability,scope)!=observed:raise ContractError('DRIFT')
    pins=tuple((key,extensions[key]['revision'],extensions[key]['version'],artifacts[extensions[key]['artifact_id']]['digest']) for key in sorted(selected_extensions))
    selected_sources={s for key in selected_skills for s in skills[key]['instruction_source_ids']}
    return BundlePlan(scope,pins,tuple(sorted(selected_skills)),tuple(sorted(selected_agents)),tuple(sorted(selected_sources)))
