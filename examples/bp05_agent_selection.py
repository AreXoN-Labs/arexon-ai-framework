"""Synthetic need-based selection and decision-cache demonstration, not AI quality."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'examples'))
from arexon.cli.semantic import SelectionSession
from arexon.cli.decisions import DecisionCache
from arexon.contracts.validation import canonical
from bp05_mvp_cli import scenario


def run_demo():
    values,packet,sources=scenario();packet['format_version']='2.0'
    skill=packet['catalog']['skills'][0]['record_id'];agent=packet['catalog']['agents'][0]['record_id']
    packet['requirements']=dict(format_version='2.0',skill_ids=[],agent_ids=[],actions=['metadata.read','source.read'],
        agent_sources={agent:[packet['instructions'][0]['source_id']]})
    stages=[dict(stage_id='prepare',query='Prepare supplied metadata and verify its original instruction pages.')]
    def session():return SelectionSession(values['contracts'],packet,stages,allowed_actions=('metadata.read','source.read'),
        agent_policy='NEED_BASED',decision_scope='synthetic-demo:offline:epoch1')
    a=session();index=a.catalog_page(view='INDEX');full=a.catalog_page()
    proposal=dict(format_version='1.0',snapshot_digest=a.snapshot_digest,revision=1,parent_digest=None,
        stages=[dict(stage_id='prepare',requirements=[dict(requirement_id='metadata',evidence='Prepare supplied metadata',
            skill_ids=[skill],agent_ids=[agent],state='SELECTED',confidence='HIGH',reason='Synthetic example only')],
            agent_needs=[dict(agent_id=agent,decision='OMIT',need='NONE',evidence='Prepare supplied metadata',specialty='',
                expected_output='',why_agent='This stage needs instruction preparation without a separate specialist output.',confidence='HIGH')])])
    a.propose(proposal);cache=DecisionCache();cache.remember(a)
    b=session();start=perf_counter_ns();result=cache.reuse(b);reuse=perf_counter_ns()-start
    host,receipt=b.prepare(sources);host2,_=b.prepare(sources)
    return dict(scope='Synthetic protocol and cache demo; actual model selection NOT_RUN; native delivery UNKNOWN',
        status=result['status'],selected_skills=len(result['stage_selection'][0]['skill_ids']),
        selected_agents=len(result['stage_selection'][0]['agent_ids']),withheld_agents=len(result['stage_selection'][0]['withheld_agent_ids']),
        index_bytes=len(canonical(index)),full_catalog_bytes=len(canonical(full)),decision_revalidation_ns=reuse,
        decision_cache=cache.report(),same_preparation_host=host is host2,preparation_cache=host.performance_report()['cache'],
        context_plan_digest=receipt['context_plan_digest'],semantic_completeness=receipt['semantic_completeness'],
        actual_provider_tokens='UNAVAILABLE',framework_provider_api_requests=0)


if __name__=='__main__':print(json.dumps(run_demo(),indent=2))
