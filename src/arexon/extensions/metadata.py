"""BP05 supplied catalog semantics; no file scan, rights admission or activation."""
import re
from arexon.contracts.supplied import SuppliedContracts
from arexon.contracts.validation import ContractError,canonical,strict_json,identity
from arexon.extensions import KINDS,TYPES,_acyclic,_closure
from arexon.policies import portable_path


def _need(value,code='INVALID_INPUT'):
    if not value:raise ContractError(code)


def validate_catalog(catalog,*,contracts,project_id):
    return _validated_catalog(catalog,contracts=contracts,project_id=project_id)[1]


def _validated_catalog(catalog,*,contracts,project_id):
    """One owned frozen document plus verdict for internal same-call composition."""
    _need(type(contracts) is SuppliedContracts)
    _need(type(project_id) is str and re.fullmatch(r'prj-[0-9a-f]{32}',project_id) is not None)
    catalog=strict_json(canonical(catalog))
    _need(type(catalog) is dict and set(catalog)==set(KINDS))
    groups={};all_ids=set()
    for group in KINDS:
        _need(type(catalog[group]) is list and len(catalog[group])<=1000)
        groups[group]={}
        for value in catalog[group]:
            value=contracts.record(value,TYPES[group])
            _need(value['project_id']==project_id,'DENIED')
            key=value['record_id'];_need(key not in all_ids,'CONFLICT');all_ids.add(key);groups[group][key]=value
    extensions,artifacts,skills,agents,sources=[groups[k] for k in KINDS]
    names=set();resources={};aliases=set();used_artifacts=set()
    for extension in extensions.values():
        name=(extension['namespace'],extension['name']);_need(name not in names,'CONFLICT');names.add(name)
        version=extension['version']
        _need(re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?',version) is not None)
        if '-' in version:_need(not any(s.isdigit() and len(s)>1 and s[0]=='0' for s in version.split('-',1)[1].split('.')))
        _need(bool(extension['license_expression'].strip()) and bool(extension['provenance_source_ids']),'INCOMPLETE')
        _need(extension['license_expression']=='MIT','UNSUPPORTED')  # Initial metadata profile, never legal clearance.
        _need(extension['executable_entry'] is None and 'EXECUTABLE' not in extension['resource_kinds'],'UNSUPPORTED')
        _need(set(extension['provenance_source_ids']+extension['notice_source_ids'])<=set(sources),'INCOMPLETE')
        artifact=artifacts.get(extension['artifact_id']);_need(artifact is not None,'INCOMPLETE')
        _need(artifact['digest']==identity(extension) and artifact['byte_length']==len(canonical(extension)),'DRIFT')
        _need(artifact['record_id'] not in used_artifacts,'CONFLICT');used_artifacts.add(artifact['record_id'])
        _need(len(extension['resource_kinds'])==len(set(extension['resource_kinds'])) and
              set(extension['resource_kinds'])=={r['kind'] for r in extension['resources']})
        for resource in extension['resources']:
            path=resource['path'];portable_path(path)
            _need(path not in resources and path.casefold() not in aliases,'CONFLICT')
            _need(resource['kind']!='EXECUTABLE' and path.rsplit('.',1)[-1].lower() in ('md','txt','json','toml'),'UNSUPPORTED')
            resources[path]=resource;aliases.add(path.casefold())
    _need(set(artifacts)==used_artifacts,'INCOMPLETE')
    paths={}
    for source in sources.values():
        _need(source['source_kind']=='FILE' and source['repository_revision'] is None,'UNSUPPORTED')
        _need(source['retention']=='METADATA_ONLY' and source['trust_role']=='UNTRUSTED_DATA','DENIED')
        portable_path(source['locator']);_need(source['locator'] not in paths,'CONFLICT');paths[source['locator']]=source
        _need(set(source['parent_source_ids'])<=set(sources),'INCOMPLETE')
    _need(set(paths)==set(resources),'INCOMPLETE')
    for path,resource in resources.items():
        source=paths[path];_need(source['digest']==resource['digest'] and source['byte_length']==resource['byte_length'],'DRIFT')
    for artifact in artifacts.values():_need(set(artifact['source_ids'])<=set(sources),'INCOMPLETE')
    for skill in skills.values():
        _need(skill['extension_id'] in extensions and set(skill['instruction_source_ids'])<=set(sources),'INCOMPLETE')
        _need(skill['activation'] in ('DECLARED','SELECTED','DISABLED'),'DENIED')
        _need(all(resources[sources[s]['locator']]['kind']!='DATA' for s in skill['instruction_source_ids']),'DENIED')
    for agent in agents.values():
        _need(agent['extension_id'] in extensions and set(agent['skill_ids'])<=set(skills),'INCOMPLETE')
        _need(agent['launch_state']=='METADATA_ONLY' and agent['context_plan_id'] is None,'DENIED')
    for group in (skills,agents):
        _need(len({r['name'] for r in group.values()})==len(group),'CONFLICT')
    _acyclic({k:v['dependency_ids'] for k,v in extensions.items()})
    _acyclic({k:v['dependencies'] for k,v in skills.items()})
    _acyclic({k:v['parent_source_ids'] for k,v in sources.items()})
    verdict=dict(metadata_status='PASS',catalog_digest=identity(catalog),record_ids=sorted(all_ids),
                rights='NOT_RUN',provenance='DECLARED_NOT_VERIFIED',source_observation='NOT_RUN',
                task_correctness='NOT_RUN',activation='UNSUPPORTED',execution='UNSUPPORTED')
    return catalog,verdict


def select_bundle(catalog,*,contracts,project_id,skill_ids=(),agent_ids=()):
    """Resolve declared selections and resource owners, without loading or launching.

    Catalog order and selection order are sets here. Instruction precedence is not
    inferred. The resulting identity is supplied metadata, never a rights witness.
    """
    catalog,_=_validated_catalog(catalog,contracts=contracts,project_id=project_id)
    return _bundle_from_validated(catalog,project_id=project_id,skill_ids=skill_ids,agent_ids=agent_ids)


def _bundle_from_validated(catalog,*,project_id,skill_ids=(),agent_ids=()):
    """Internal only: consume the owned document from _validated_catalog.

    Never accepts a serialized PASS/skip-validation flag. Public callers always
    validate their complete input; no access/rights authority is conferred here.
    """
    for group in KINDS:catalog[group].sort(key=lambda value:value['record_id'])
    groups={k:{v['record_id']:v for v in catalog[k]} for k in KINDS}
    extensions,artifacts,skills,agents,sources=[groups[k] for k in KINDS]
    for values,available in ((skill_ids,skills),(agent_ids,agents)):
        _need(type(values) in (list,tuple) and len(values)<=1000 and all(type(v) is str for v in values))
        _need(len(values)==len(set(values)),'CONFLICT')
        _need(set(values)<=set(available),'INCOMPLETE')
    selected_agents=set(agent_ids);selected_skills=set(skill_ids)
    for key in selected_agents:selected_skills.update(agents[key]['skill_ids'])
    selected_skills=_closure({k:v['dependencies'] for k,v in skills.items()},selected_skills)
    _need(all(skills[k]['activation']!='DISABLED' for k in selected_skills),'DENIED')
    selected_sources={s for key in selected_skills for s in skills[key]['instruction_source_ids']}
    owners={r['path']:key for key,v in extensions.items() for r in v['resources']}
    selected_extensions={skills[k]['extension_id'] for k in selected_skills}|{agents[k]['extension_id'] for k in selected_agents}
    selected_extensions.update(owners[sources[k]['locator']] for k in selected_sources)
    selected_extensions=_closure({k:v['dependency_ids'] for k,v in extensions.items()},selected_extensions)
    selected_artifacts={extensions[k]['artifact_id'] for k in selected_extensions}
    pins=[]
    for available,keys in ((extensions,selected_extensions),(artifacts,selected_artifacts),
                           (skills,selected_skills),(agents,selected_agents),(sources,selected_sources)):
        pins.extend(dict(record_id=k,revision=available[k]['revision'],metadata_digest=identity(available[k])) for k in sorted(keys))
    data=dict(project_id=project_id,catalog_digest=identity(catalog),selected_extension_ids=sorted(selected_extensions),
              selected_skill_ids=sorted(selected_skills),selected_agent_ids=sorted(selected_agents),source_ids=sorted(selected_sources),
              pins=sorted(pins,key=lambda v:v['record_id']),source_records=[sources[k] for k in sorted(selected_sources)],
              requested_actions=sorted({a for k in selected_skills for a in skills[k]['requested_actions']}|
                                       {a for k in selected_agents for a in agents[k]['requested_actions']}))
    return dict(**data,selection_digest=identity(data),source_observation='NOT_RUN',rights='NOT_RUN',
                instructions_loaded=0,activation='UNSUPPORTED',execution='UNSUPPORTED')
