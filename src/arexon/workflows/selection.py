"""Deterministic matching of declared action requirements, not semantic competence."""
from arexon.contracts.validation import ContractError,canonical,strict_json,identity
from arexon.extensions.metadata import _validated_catalog,_bundle_from_validated
from arexon.extensions import _closure


def _need(value,code='INVALID_INPUT'):
    if not value:raise ContractError(code)


def resolve_requirements(catalog,requirements,*,contracts,project_id):
    requirements=strict_json(canonical(requirements))
    catalog,_=_validated_catalog(catalog,contracts=contracts,project_id=project_id)
    _need(type(requirements) is dict)
    explicit=set(requirements)=={'format_version','skill_ids','agent_ids','actions'}
    _need(explicit or set(requirements)=={'skill_ids','agent_id','actions'})
    if explicit:_need(requirements['format_version']=='2.0','UNSUPPORTED')
    roots=requirements['skill_ids'];actions=requirements['actions'];agent=None if explicit else requirements['agent_id']
    _need(type(roots) is list and type(actions) is list and len(roots)<=1000 and len(actions)<=4096)
    _need(all(type(v) is str for v in roots+actions))
    _need(len(set(roots))==len(roots) and len(set(actions))==len(actions),'CONFLICT')
    skills={v['record_id']:v for v in catalog['skills']};agents={v['record_id']:v for v in catalog['agents']}
    _need(set(roots)<=set(skills),'INCOMPLETE');_need(agent is None or type(agent) is str)
    if explicit:
        selected=requirements['agent_ids'];_need(type(selected) is list and len(selected)<=1000 and all(type(k) is str for k in selected))
        _need(len(selected)==len(set(selected)),'CONFLICT');_need(set(selected)<=set(agents),'INCOMPLETE')
        bundle=_bundle_from_validated(catalog,project_id=project_id,skill_ids=roots,agent_ids=selected)
        _need(set(actions)<=set(bundle['requested_actions']),'INCOMPLETE')
        return dict(bundle=bundle,requirements_digest=identity(requirements),authority='NOT_ADMITTED',basis='Explicit multiple inert agents and full declared dependency closure',declared_actions=sorted(actions),candidate_agents=len(selected))
    if agent not in (None,'AUTO'):_need(agent in agents,'INCOMPLETE')
    candidates=sorted(agents) if agent=='AUTO' else [agent]
    graph={k:v['dependencies'] for k,v in skills.items()};eligible=[]
    for key in candidates:
        selected=set(roots)
        if key is not None:selected.update(agents[key]['skill_ids'])
        selected=_closure(graph,selected)
        if any(skills[k]['activation']=='DISABLED' for k in selected):continue
        declared={a for k in selected for a in skills[k]['requested_actions']}
        if key is not None:declared.update(agents[key]['requested_actions'])
        if set(actions)<=declared:eligible.append((len(selected),key or '',key))
    _need(bool(eligible),'INCOMPLETE');chosen=min(eligible)[2]
    bundle=_bundle_from_validated(catalog,project_id=project_id,skill_ids=roots,agent_ids=[] if chosen is None else [chosen])
    return dict(bundle=bundle,requirements_digest=identity(requirements),authority='NOT_ADMITTED',
        basis='Declared action coverage, smallest skill dependency closure, stable agent ID; not observed competence',
        declared_actions=sorted(actions),candidate_agents=len(candidates) if agent is not None else 0)
