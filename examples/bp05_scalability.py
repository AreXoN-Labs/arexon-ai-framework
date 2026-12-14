"""Deterministic original supplied-data benchmark; no native/model qualification.

All three modes use the same C08 workflow and exact sources. Full-library mode
explicitly selects every skill; selective modes use the agent's three-skill chain.
Fixture/schema setup and imports are outside timings. No FILE ingestion is tested.
"""
import copy
import hashlib
import io
import json
from pathlib import Path
import statistics
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'examples'))
from bp05_supplied_context import inputs
from arexon.cli import result_for
from arexon.cli.workflow import WorkflowHost
from arexon.contracts.validation import canonical,identity
from arexon.performance import PerformanceMonitor
from arexon.readers.pages import TranscriptVerifier

SIZES=(10,50,100,300,500)


def identifier(prefix,number):return prefix+'-'+format(number,'032x')


def scenario(size,*,duplicates=False):
    if type(size) is not int or size not in SIZES:raise ValueError('Unsupported fixture size')
    v=inputs();base=v['catalog'];catalog={k:[] for k in base};sources={};descriptors=[]
    # Five skills share an exact instruction Source; shared dependencies and
    # instruction aliases must not duplicate body transport.
    groups=(size+4)//5
    for group in range(groups+1):
        global_rule=group==groups;number=10000+group
        raw=(('Mandatory original guidance\n' if global_rule else 'Original group '+str(group)+' guidance\n')*500).encode()[:2048 if global_rule else 8192]
        source=copy.deepcopy(base['sources'][0]);source.update(record_id=identifier('src',number),locator='global.md' if global_rule else 'skill-'+str(group)+'.md',digest='sha256:'+hashlib.sha256(raw).hexdigest(),byte_length=len(raw))
        extension=copy.deepcopy(base['extensions'][0]);extension.update(record_id=identifier('ext',number),name='library-'+str(group),artifact_id=identifier('art',number),provenance_source_ids=[source['record_id']])
        extension['resources']=[dict(path=source['locator'],digest=source['digest'],byte_length=len(raw),kind='GUIDANCE')]
        artifact=copy.deepcopy(base['artifacts'][0]);artifact.update(record_id=extension['artifact_id'],digest=identity(extension),byte_length=len(canonical(extension)),source_ids=[source['record_id']])
        for key,record in (('sources',source),('extensions',extension),('artifacts',artifact)):catalog[key].append(record)
        sources[source['record_id']]=raw
        d=dict(source_id=source['record_id'],instruction_id=identifier('ins',number),artifact_id=identifier('art',20000+group),mandatory=global_rule,page_bytes=4096)
        if global_rule:descriptors.insert(0,d)
        else:descriptors.append(d)
    for index in range(size):
        skill=copy.deepcopy(base['skills'][0]);skill.update(record_id=identifier('skl',30000+index),name='skill-'+str(index),extension_id=catalog['extensions'][index//5]['record_id'],instruction_source_ids=[catalog['sources'][index//5]['record_id']],requested_actions=['metadata.read'] if index==2 else [],dependencies=[] if index==0 or index>2 else [identifier('skl',30000+index-1)])
        catalog['skills'].append(skill)
    agent=copy.deepcopy(base['agents'][0]);agent.update(record_id=identifier('agt',40000),name='task-agent',extension_id=catalog['extensions'][0]['record_id'],skill_ids=[identifier('skl',30002)])
    catalog['agents']=[agent]
    task=copy.deepcopy(v['task']);task['source_ids']=[s['record_id'] for s in catalog['sources']]
    acceptance=copy.deepcopy(v['acceptance']);acceptance['source_set_digest']=identity(sorted([{k:s[k] for k in ('record_id','revision','digest')} for s in catalog['sources']],key=lambda r:r['record_id']))
    # Retain the approved criterion subject ID while extending the Task source set.
    acceptance['checks'][0]['subject_id']=catalog['sources'][0]['record_id']
    acceptance['checks'][0]['expected_digest']=catalog['sources'][0]['digest']
    artifact=copy.deepcopy(v['subjects'][1]);artifact.update(digest=identity(acceptance),byte_length=len(canonical(acceptance)),source_ids=[catalog['sources'][0]['record_id']])
    if duplicates:descriptors.append(copy.deepcopy(descriptors[1]))
    packet=dict(format_version='1.0',task=task,acceptance=acceptance,subjects=catalog['sources']+[artifact],catalog=catalog,
        requirements=dict(skill_ids=[],agent_id='AUTO',actions=['metadata.read']),instructions=descriptors,
        context_seed={k:x for k,x in v['context'].items() if k not in ('project_id','source_set_digest','bundle_digest')},context_id=v['context_id'])
    return v['contracts'],packet,sources


def collect(host,packet):
    cursor=None;seen=set();records=[]
    while True:
        args=['context','plan','--input','-']+(['--cursor',cursor] if cursor else [])
        response,_=result_for(args,None,workflow_host=host,workflow_stream=io.BytesIO(canonical(packet)))
        if response['exit_code']!=0:raise RuntimeError('Source benchmark rejected: '+response['outcome'])
        records.extend(response['records']);cursor=response['next_cursor']
        if cursor is None:break
        if cursor in seen:raise AssertionError('Repeated metadata cursor')
        seen.add(cursor)
    if len({r['record_id'] for r in records})!=len(records):raise AssertionError('Duplicate metadata page record')
    context=next(r for r in records if r['record_type']=='ContextPlan')
    if {r['record_id'] for r in records if r['record_type']=='Instruction'}!=set(context['required_instruction_ids']):raise AssertionError('Missing required metadata page')
    return host.client_metadata(),records


def prepare(host,packet):
    meta,records=collect(host,packet);verify_metadata_records(records,meta);return meta


def verify_metadata_records(records,meta):
    """Closed collected response set; host metadata cannot fill a missing page."""
    by_id={r['record_id']:r for r in records}
    if len(by_id)!=len(records):raise AssertionError('Duplicate metadata record')
    context=by_id.get(meta['context_id'])
    if context is None or context['record_type']!='ContextPlan':raise AssertionError('Missing context')
    previews=[r for r in records if r['record_type']=='Artifact' and r['media_type']=='application/vnd.arexon.delivery-plan+json']
    if len(previews)!=1:raise AssertionError('Missing delivery plan artifact')
    preview=previews[0];body={k:v for k,v in meta.items() if k!='plan_digest'}
    if preview['digest']!=identity(body) or preview['byte_length']!=len(canonical(body)):raise AssertionError('Delivery artifact drift')
    expected={meta['context_id'],preview['record_id']};originals={r['record_id']:r for r in meta['records']}
    for instruction_id in context['required_instruction_ids']:
        instruction=by_id.get(instruction_id)
        if instruction is None or instruction['record_type']!='Instruction':raise AssertionError('Missing instruction')
        artifact=by_id.get(instruction['manifest_artifact_id'])
        if artifact is None or artifact['record_type']!='Artifact':raise AssertionError('Missing manifest artifact')
        manifest=next(s['manifest'] for s in meta['sources'] if s['source_id']==instruction['source_id'])
        if artifact['digest']!=instruction['plan_digest'] or artifact['digest']!=identity(manifest) or artifact['byte_length']!=len(canonical(manifest)):raise AssertionError('Manifest artifact drift')
        expected.update((instruction_id,artifact['record_id']))
    if set(by_id)!=expected:raise AssertionError('Orphan metadata record')
    if any(by_id[k]!=originals[k] for k in expected-{preview['record_id']}):raise AssertionError('Metadata body drift')


def verify(host,meta,expected_skills,expected_sources):
    context=next(r for r in meta['records'] if r['record_type']=='ContextPlan')
    if set(context['selected_skill_ids'])!=set(expected_skills):raise AssertionError('Skill selection differs from oracle')
    if {s['source_id'] for s in meta['sources']}!=set(expected_sources):raise AssertionError('Required sources differ from oracle')
    delivery=host.client_packet(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])
    checks={s['source_id']:TranscriptVerifier(s['manifest'],expected_plan=identity(s['manifest']),expected_scope=meta['scope_key'],current_scope=meta['scope_key']) for s in meta['sources']}
    count=0;wire=0
    for frame in delivery.iter_pages(expected_plan=meta['plan_digest'],current_scope=meta['scope_key']):
        checks[frame['source_id']].accept(frame,current_scope=meta['scope_key']);count+=1;wire+=len(canonical(frame))
    for check in checks.values():
        if check.finish(current_scope=meta['scope_key'])['transcript_status']!='COMPLETE_IN_SCOPE':raise AssertionError('Incomplete transcript')
    return dict(correct_selection=True,mandatory_and_dependencies_present=True,pages_verified=count,context_metadata_bytes=len(canonical(meta)),
        page_frames_bytes=wire,verified_content_bytes=sum(s['manifest']['source_byte_length'] for s in meta['sources']),
        selected_skills=len(context['selected_skill_ids']),selected_agents=len(context['selected_agent_ids']),instructions=meta['instructions'])


def measure(size,*,duplicates=False):
    contracts,selective,sources=scenario(size,duplicates=duplicates);full=copy.deepcopy(selective)
    full['requirements']['skill_ids']=[s['record_id'] for s in full['catalog']['skills']]
    results={};expected_selective=[identifier('skl',30000+i) for i in range(3)]
    for mode,packet in (('full_library',full),('selective',selective),('selective_cached',selective)):
        samples=[];last=None;host=None
        for _ in range(3):
            host=WorkflowHost(contracts,sources,project_id=packet['task']['project_id'])
            if mode=='selective_cached':prepare(host,packet)
            start=time.perf_counter_ns();cpu=time.process_time_ns();last,records=collect(host,packet)
            samples.append(dict(wall_ns=time.perf_counter_ns()-start,process_cpu_ns=time.process_time_ns()-cpu))
            verify_metadata_records(records,last)
        expected_skills=[s['record_id'] for s in packet['catalog']['skills']] if mode=='full_library' else expected_selective
        expected_sources=list(sources) if mode=='full_library' else [packet['catalog']['sources'][0]['record_id'],packet['catalog']['sources'][-1]['record_id']]
        oracle=verify(host,last,expected_skills,expected_sources)
        host=WorkflowHost(contracts,sources,project_id=packet['task']['project_id'])
        if mode=='selective_cached':prepare(host,packet)
        captured=[]
        def observed_prepare():captured.append(collect(host,packet))
        observer=PerformanceMonitor(memory=True);observer.measure('benchmark.prepare',observed_prepare)
        traced=observer.report()['operations'][0]
        verify_metadata_records(captured[0][1],captured[0][0])
        cache_prime=None
        if mode=='selective_cached':
            prime_host=WorkflowHost(contracts,sources,project_id=packet['task']['project_id'])
            prime_observer=PerformanceMonitor(memory=True)
            primed=[]
            def observed_prime():primed.append(collect(prime_host,packet))
            prime_observer.measure('benchmark.cache_prime',observed_prime)
            cache_prime=prime_observer.report()['operations'][0]
            verify_metadata_records(primed[0][1],primed[0][0])
        results[mode]=dict(samples=samples,median_wall_ns=int(statistics.median(x['wall_ns'] for x in samples)),
            median_process_cpu_ns=int(statistics.median(x['process_cpu_ns'] for x in samples)),separate_traced_sample=traced,
            min_wall_ns=min(x['wall_ns'] for x in samples),max_wall_ns=max(x['wall_ns'] for x in samples),
            separate_cache_prime_sample=cache_prime,cache=host.performance_report()['cache'],
            oracle=oracle,request_metadata_bytes=len(canonical(packet)))
    return dict(available_skills=size,available_agents=1,fixture_digest=identity(selective),supplied_content_bytes=sum(map(len,sources.values())),modes=results)


def main():
    if sys.argv[1:]:raise SystemExit('No arguments; five pinned deterministic sizes')
    print(json.dumps(dict(type='header',format_version='1.0',scope='Synthetic supplied-data C08 preparation; no installed/native/model benchmark',
        timing='Warm process, fixture/schema setup excluded; cached host primed outside measured region; verification outside timings',
        memory='Separate Python traced allocation trial; pre-existing fixture/raw pool excluded, not RSS/native heap. Current allocations include cache plus retained collected output. Cached trial excludes old cache; separate prime sample reports cache plus output.',
        repetitions=3,python=sys.version,tokens=dict(status='UNAVAILABLE',native_input_tokens=None,native_output_tokens=None,native_cache_tokens=None)),sort_keys=True),flush=True)
    for size in SIZES:print(json.dumps(dict(type='scenario',result=measure(size,duplicates=True)),sort_keys=True),flush=True)
    print(json.dumps(dict(type='completion',status='PASS',scenarios=len(SIZES),modes=3)),flush=True)


if __name__=='__main__':main()
