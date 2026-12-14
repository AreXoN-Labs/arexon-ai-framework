"""Synthetic end-to-end source adapter demo; never installed/native admission.

Trusted setup reads owned fixtures/schemas through the earlier source example.
All subsequent operations consume supplied metadata and immutable in-memory bytes.
Run with the preserved qualified interpreter -I -S -B, optionally -O.
"""
import copy
import io
import sys
import statistics
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'examples'))
from bp05_supplied_context import inputs
from arexon.cli import parse,result_for
from arexon.cli.workflow import WorkflowHost
from arexon.contracts.validation import canonical,identity
from arexon.performance import PerformanceMonitor
from arexon.readers.pages import TranscriptVerifier


def scenario():
    values=inputs();catalog=values['catalog']
    skill=catalog['skills'][0];skill['requested_actions']=['metadata.read']
    dependency=copy.deepcopy(skill);dependency.update(record_id='skl-'+'c'*32,name='validate-metadata',requested_actions=['source.read'])
    skill['dependencies']=[dependency['record_id']];catalog['skills'].append(dependency)
    # Unrelated library content is deliberately absent. Metadata can be inspected
    # for selection without opening/loading those instruction bytes.
    source=copy.deepcopy(catalog['sources'][0]);source.update(record_id='src-'+'b'*32,locator='unrelated.md')
    extension=copy.deepcopy(catalog['extensions'][0]);extension.update(record_id='ext-'+'b'*32,name='unused-extension',artifact_id='art-'+'b'*32,provenance_source_ids=[source['record_id']])
    extension['resources'][0]['path']=source['locator']
    artifact=copy.deepcopy(catalog['artifacts'][0]);artifact.update(record_id=extension['artifact_id'],digest=identity(extension),byte_length=len(canonical(extension)),source_ids=[source['record_id']])
    unused_skill=copy.deepcopy(dependency);unused_skill.update(record_id='skl-'+'b'*32,name='unused-skill',description='UNSELECTED_LIBRARY_CANARY',extension_id=extension['record_id'],instruction_source_ids=[source['record_id']],requested_actions=['runtime.inspect'])
    agent=copy.deepcopy(catalog['agents'][0]);agent.update(record_id='agt-'+'b'*32,name='unused-agent',extension_id=extension['record_id'],skill_ids=[unused_skill['record_id']])
    for key,value in (('sources',source),('extensions',extension),('artifacts',artifact),('skills',unused_skill),('agents',agent)):catalog[key].append(value)
    descriptors=[dict(source_id=x['instruction']['source_id'],instruction_id=x['instruction']['record_id'],artifact_id=x['artifact']['record_id'],mandatory=True,page_bytes=x['instruction']['page_bytes']) for x in values['instruction_inputs']]
    descriptors.append(dict(source_id=source['record_id'],instruction_id='ins-'+'b'*32,artifact_id='art-'+'c'*32,mandatory=False,page_bytes=1024))
    packet=dict(format_version='1.0',task=values['task'],acceptance=values['acceptance'],subjects=values['subjects'],catalog=catalog,
        requirements=dict(skill_ids=[],agent_id='AUTO',actions=['metadata.read','source.read']),instructions=descriptors,
        context_seed={k:v for k,v in values['context'].items() if k not in ('project_id','source_set_digest','bundle_digest')},context_id=values['context_id'])
    sources={x['instruction']['source_id']:x['raw'] for x in values['instruction_inputs']}
    return values,packet,sources


def call(host,packet,arguments):
    options,args=parse(['--format','json']+arguments)
    result,_=result_for(args,None,workflow_host=host,workflow_stream=io.BytesIO(canonical(packet)))
    if result['exit_code']!=0:raise RuntimeError('Synthetic source demonstration rejected: '+result['outcome'])
    return result


def run_demo():
    values,packet,sources=scenario()
    host=WorkflowHost(values['contracts'],sources,project_id=packet['task']['project_id'],monitor=PerformanceMonitor(memory=True))
    responses=[]
    def request(args):
        result=call(host,packet,args);responses.append(dict(operation=result['operation'],outcome=result['outcome'],data_digest=result['data_digest']));return result
    request(['task','prepare','--input','-','--criteria','-'])
    request(['task','show','--id',packet['task']['record_id'],'--input','-'])
    request(['status','task','--input','-'])
    plan=request(['context','plan','--input','-'])
    pin=next(r['digest'] for r in plan['records'] if r['record_type']=='Artifact' and r['media_type']=='application/vnd.arexon.delivery-plan+json')
    request(['context','show','--id',packet['context_id'],'--input','-','--expected-plan',pin])
    for instruction in (r for r in plan['records'] if r['record_type']=='Instruction'):
        for ordinal in range(instruction['page_count']):
            request(['read','page','--input','-','--instruction',instruction['record_id'],'--ordinal',str(ordinal),'--expected-plan',instruction['plan_digest']])
    request(['task','handoff','--input','-','--adapter','codex','--expected-plan',pin])
    # A host client sink remains a separate API. This verifier consumes an in-memory
    # transcript, not a native client's observation or proof of instruction use.
    meta=host.client_metadata();delivery=host.client_packet(expected_plan=pin,current_scope=meta['scope_key'])
    verifiers={s['source_id']:TranscriptVerifier(s['manifest'],expected_plan=identity(s['manifest']),expected_scope=meta['scope_key'],current_scope=meta['scope_key']) for s in meta['sources']}
    wire_bytes=0
    for frame in delivery.iter_pages(expected_plan=pin,current_scope=meta['scope_key']):
        wire_bytes+=len(canonical(frame));verifiers[frame['source_id']].accept(frame,current_scope=meta['scope_key'])
    checks=[v.finish(current_scope=meta['scope_key']) for v in verifiers.values()]
    if 'UNSELECTED_LIBRARY_CANARY' in canonical(meta).decode():raise RuntimeError('Unselected content leaked')
    return dict(scope='Synthetic supplied-data source adapter; no installed CLI/FILE/store/native client qualification',
        operations=responses,task_state=packet['task']['state'],packet_plan_digest=pin,
        catalog_skills=len(packet['catalog']['skills']),catalog_agents=len(packet['catalog']['agents']),
        selected_skills=meta['selected_skills'],selected_agents=meta['selected_agents'],required_instructions=meta['instructions'],
        pages_verified=sum(c['page_count'] for c in checks),transcripts=[c['transcript_status'] for c in checks],
        unselected_raw_bytes_supplied=False,unselected_content_in_packet=False,page_frames_serialized_bytes=wire_bytes,
        client_delivery=meta['client_delivery'],current_authority=meta['current_authority'],source_observation=meta['source_observation'],storage=meta['storage'],
        performance=host.performance_report())


def measure_demo():
    """Three source-only repeats; no model benchmark or native resource claim."""
    values,packet,sources=scenario();samples={k:[] for k in ('cold_plan','cached_plan','page_stream_and_verify')}
    def new_host():return WorkflowHost(values['contracts'],sources,project_id=packet['task']['project_id'])
    def plan(host):return call(host,packet,['context','plan','--input','-'])
    def stream(host):
        meta=host.client_metadata();delivery=host.client_packet(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])
        checks={s['source_id']:TranscriptVerifier(s['manifest'],expected_plan=identity(s['manifest']),expected_scope=meta['scope_key'],current_scope=meta['scope_key']) for s in meta['sources']}
        for frame in delivery.iter_pages(expected_plan=meta['plan_digest'],current_scope=meta['scope_key']):checks[frame['source_id']].accept(frame,current_scope=meta['scope_key'])
        for check in checks.values():check.finish(current_scope=meta['scope_key'])
    for _ in range(3):
        host=new_host()
        for name,callback in (('cold_plan',lambda:plan(host)),('cached_plan',lambda:plan(host)),('page_stream_and_verify',lambda:stream(host))):
            wall=time.perf_counter_ns();cpu=time.process_time_ns();callback()
            samples[name].append(dict(wall_ns=time.perf_counter_ns()-wall,process_cpu_ns=time.process_time_ns()-cpu))
    memory={}
    for name in samples:
        host=new_host()
        if name!='cold_plan':plan(host)
        monitor=PerformanceMonitor(memory=True)
        monitor.measure(name,lambda:stream(host) if name=='page_stream_and_verify' else plan(host))
        memory[name]=monitor.report()['operations'][0]
    meta=host.client_metadata();delivery=host.client_packet(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])
    return dict(scope='Synthetic in-memory source adapter, setup/imports excluded; no installed/native/model benchmark',
        python=sys.version,baseline='New functionality; no earlier equivalent adapter or superiority claim',samples=samples,
        median_untraced={name:{key:int(statistics.median(r[key] for r in rows)) for key in ('wall_ns','process_cpu_ns')} for name,rows in samples.items()},
        separate_traced_samples=memory,context_metadata_bytes=len(canonical(meta)),
        page_frames_serialized_bytes=sum(len(canonical(f)) for f in delivery.iter_pages(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])),
        supplied_instruction_bytes=sum(len(raw) for raw in sources.values()),pages=meta['pages'],
        selected_skills=meta['selected_skills'],catalog_skills=len(packet['catalog']['skills']),selected_agents=meta['selected_agents'],catalog_agents=len(packet['catalog']['agents']),
        tokens=host.performance_report()['tokens'],memory_scope='Python traced allocations only, not RSS/native heap; traced timing is separate')


if __name__=='__main__':
    if sys.argv[1:] not in ([],['--demo'],['--measure']):raise SystemExit('Use --demo or --measure; synthetic source fixture only')
    print(canonical(measure_demo() if sys.argv[1:]==['--measure'] else run_demo()).decode())
