"""Owner source-selection criteria over supplied, independently checked counts.

This does not authenticate measurements, gold, models or native integrations.
It prevents partial stage tolerance from hiding required instruction omissions.
"""
from arexon.contracts.validation import ContractError,canonical,strict_json

FIELDS=('planned_tasks','complete_tasks','planned_stages','exact_stages',
    'required_skill_groups','matched_skill_groups','required_agent_groups','matched_agent_groups',
    'required_source_groups','matched_source_groups','mandatory_retained_tasks','dependencies_retained_tasks',
    'identity_verified_tasks','delivery_cache_verified_tasks','decision_cache_verified_tasks')


def qualify_selection(counts):
    counts=strict_json(canonical(counts))
    if type(counts) is not dict or set(counts)!=set(FIELDS)|{'format_version'} or counts['format_version']!='1.0':
        raise ContractError('INVALID_INPUT')
    if not all(type(counts[k]) is int and 0<=counts[k]<=1000000000 for k in FIELDS):raise ContractError('INVALID_INPUT')
    c=counts;tasks=c['planned_tasks'];stages=c['planned_stages']
    # This profile qualifies nonempty skill/instruction cohorts. Zero required
    # agents is explicitly applicable when the supplied reference requires none.
    if not (0<tasks<=stages and c['required_skill_groups']>0 and c['required_source_groups']>0):raise ContractError('INVALID_INPUT')
    pairs=[('exact_stages','planned_stages')]+[(f'matched_{k}_groups',f'required_{k}_groups') for k in ('skill','agent','source')]
    if any(c[a]>c[b] for a,b in pairs):raise ContractError('INVALID_INPUT')
    task_counts=('complete_tasks','mandatory_retained_tasks','dependencies_retained_tasks',
        'identity_verified_tasks','delivery_cache_verified_tasks','decision_cache_verified_tasks')
    if any(c[k]>tasks for k in task_counts):raise ContractError('INVALID_INPUT')
    gates={
        'first_attempt_complete':c['complete_tasks']==tasks,
        'stage_exactness':c['exact_stages']*100>=stages*95,
        'required_skills':c['matched_skill_groups']==c['required_skill_groups'],
        'required_agents':c['matched_agent_groups']==c['required_agent_groups'],
        'required_sources':c['matched_source_groups']==c['required_source_groups'],
        'host_mandatory':c['mandatory_retained_tasks']==tasks,
        'selected_dependencies':c['dependencies_retained_tasks']==tasks,
        'identity':c['identity_verified_tasks']==tasks,
        'delivery_cache':c['delivery_cache_verified_tasks']==tasks,
        'decision_cache':c['decision_cache_verified_tasks']==tasks}
    return dict(format_version='1.0',profile='source-selection-owner-1.0',status='PASS' if all(gates.values()) else 'FAIL',
        gates={k:'PASS' if v else 'FAIL' for k,v in gates.items()},counts=counts,
        scope='SUPPLIED_COUNTS_ONLY; independent evidence reconciliation required; no native/platform/distribution qualification')
