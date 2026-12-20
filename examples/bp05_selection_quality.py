"""Finite public-corpus routing evaluation; gold never enters candidate requests."""
import argparse
import json
import statistics
import time
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'examples'))
from bp05_public_corpus import load_corpus,packet_for
from bp05_scalability import collect,verify_metadata_records
from arexon.cli.workflow import WorkflowHost
from arexon.performance import PerformanceMonitor
from arexon.readers.pages import TranscriptVerifier
from arexon.contracts.validation import canonical,identity


def closure(corpus,aliases):
    # Independent reference traversal, not the candidate's closure implementation.
    graph=corpus['suite']['profile_dependencies'];pending=list(aliases);result=set()
    while pending:
        value=pending.pop()
        if value in result:continue
        result.add(value);pending.extend(graph.get(value,[]))
    return result


def reference(corpus,gold):
    names=corpus['aliases'];sg=gold['required_skills'];ag=gold['required_agents']
    allowed_skills=closure(corpus,gold['allowed_skills']);required_skills=list(sg)
    # Common dependencies of a required alternative group are required regardless
    # of which legitimate alternative satisfies it.
    for group in sg:
        common=set.intersection(*(closure(corpus,[x])-{x} for x in group))
        required_skills.extend([[x] for x in sorted(common)])
    allowed_agents=gold['allowed_agents'];source_groups=[[names['framework/boundary']['source_id']]]
    source_groups += [[names[x]['source_id'] for x in group] for group in required_skills+ag]
    unique=lambda groups:list({tuple(sorted(g)):g for g in groups}.values())
    return dict(skills=dict(required_groups=unique([[names[x]['record_id'] for x in g] for g in required_skills]),allowed=sorted(names[x]['record_id'] for x in allowed_skills)),
        agents=dict(required_groups=[[names[x]['record_id'] for x in g] for g in ag],allowed=sorted(names[x]['record_id'] for x in allowed_agents)),
        sources=dict(required_groups=unique(source_groups),allowed=sorted({names[x]['source_id'] for x in allowed_skills|set(allowed_agents)}|{names['framework/boundary']['source_id']})))


def evaluate(corpus,case,meta,*,full=False):
    monitor=PerformanceMonitor();delivered={s['source_id']:s['manifest']['source_byte_length'] for s in meta['sources']}
    context=next(r for r in meta['records'] if r['record_type']=='ContextPlan');stages={r['stage_id']:r for r in meta['selection']['stage_selection']}
    if len(case['intent']['stages'])!=len(case['gold_stages']):raise AssertionError('Incomplete stage reference')
    if not full:
        expected_ids={s['stage_id'] for s in case['intent']['stages']}
        if len(stages)!=len(meta['selection']['stage_selection']) or set(stages)!=expected_ids:raise AssertionError('Incomplete or duplicate stage trace')
        for stage in stages.values():
            if not (set(stage['skill_ids'])<=set(context['selected_skill_ids']) and set(stage['agent_ids'])<=set(context['selected_agent_ids']) and set(stage['instruction_source_ids'])<=set(delivered)):
                raise AssertionError('Stage trace is not bound to actual prepared context')
    references=[]
    for intent,gold in zip(case['intent']['stages'],case['gold_stages']):
        if full:observed=dict(skills=context['selected_skill_ids'],agents=context['selected_agent_ids'],sources=sorted(delivered))
        else:
            stage=stages[intent['stage_id']]
            observed=dict(skills=stage['skill_ids'],agents=stage['agent_ids'],sources=sorted((set(stage['instruction_source_ids'])|{corpus['aliases']['framework/boundary']['source_id']})&set(delivered)))
        expected=reference(corpus,gold);references.append(expected)
        monitor.record_quality(case['case_id']+'.'+intent['stage_id'],observed,expected,source_bytes=delivered)
    rows=monitor.report()['selection_quality']
    union={}
    for kind in ('skills','agents','sources'):
        groups={tuple(sorted(g)):g for r in references for g in r[kind]['required_groups']}
        union[kind]=dict(required_groups=list(groups.values()),allowed=sorted({x for r in references for x in r[kind]['allowed']}))
    from arexon.performance.quality import selection_quality
    task=selection_quality(dict(skills=context['selected_skill_ids'],agents=context['selected_agent_ids'],sources=sorted(delivered)),union,source_bytes=delivered)
    exact=sum(r['result']['quality_status']=='PASS' for r in rows) if not task['unnecessary_loaded_sources'] else 0
    return dict(stage_results=rows,task_union_result=task,fully_correct_stages=exact,stages=len(rows),
        false_choices=sum(r['result']['false_choices'] for r in rows),missing_required_groups=sum(r['result']['missing_required_groups'] for r in rows),
        unnecessary_loaded_sources=task['unnecessary_loaded_sources'],unnecessary_loaded_bytes=task['unnecessary_loaded_bytes'],
        quality_status='PASS' if all(r['result']['quality_status']=='PASS' for r in rows) and task['quality_status']=='PASS' else 'PARTIAL',
        scope='Stage decision/missing counts separate from unique task-union loaded Sources/bytes; not task correctness or generalization')


def verify_delivery(host,meta):
    packet=host.client_packet(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])
    checks={s['source_id']:TranscriptVerifier(s['manifest'],expected_plan=identity(s['manifest']),expected_scope=meta['scope_key'],current_scope=meta['scope_key']) for s in meta['sources']}
    count=0
    for frame in packet.iter_pages(expected_plan=meta['plan_digest'],current_scope=meta['scope_key']):
        checks[frame['source_id']].accept(frame,current_scope=meta['scope_key']);count+=1
    for check in checks.values():
        if check.finish(current_scope=meta['scope_key'])['transcript_status']!='COMPLETE_IN_SCOPE':raise AssertionError('Incomplete supplied transcript')
    return count


def measured(corpus,packet,*,cached=False):
    samples=[];last=None;host=None
    def new_host():return WorkflowHost(corpus['contracts'],corpus['sources'],project_id=packet['task']['project_id'])
    for _ in range(3):
        host=new_host()
        if cached:
            prime,records=collect(host,packet);verify_metadata_records(records,prime)
        start=time.perf_counter_ns();cpu=time.process_time_ns();last,records=collect(host,packet)
        samples.append(dict(wall_ns=time.perf_counter_ns()-start,process_cpu_ns=time.process_time_ns()-cpu))
        verify_metadata_records(records,last)
    pages=verify_delivery(host,last);host=new_host()
    if cached:
        prime,records=collect(host,packet);verify_metadata_records(records,prime)
    captured=[];observer=PerformanceMonitor(memory=True)
    observer.measure('context.prepare',lambda:captured.append(collect(host,packet)))
    traced=observer.report()['operations'][0];verify_metadata_records(captured[0][1],captured[0][0])
    if captured[0][0]['plan_digest']!=last['plan_digest']:raise AssertionError('Nondeterministic preparation')
    prime_sample=None
    if cached:
        prime_host=new_host();primed=[];prime_observer=PerformanceMonitor(memory=True)
        prime_observer.measure('cache.prime',lambda:primed.append(collect(prime_host,packet)))
        prime_sample=prime_observer.report()['operations'][0];verify_metadata_records(primed[0][1],primed[0][0])
    delivery=host.client_packet(expected_plan=last['plan_digest'],current_scope=last['scope_key'])
    return last,dict(samples=samples,median_wall_ns=int(statistics.median(r['wall_ns'] for r in samples)),
        median_process_cpu_ns=int(statistics.median(r['process_cpu_ns'] for r in samples)),min_wall_ns=min(r['wall_ns'] for r in samples),max_wall_ns=max(r['wall_ns'] for r in samples),
        separate_traced_sample=traced,separate_cache_prime_sample=prime_sample,cache=host.performance_report()['cache'],pages_verified=pages,
        context_metadata_bytes=len(canonical(last)),page_frame_bytes=sum(len(canonical(f)) for f in delivery.iter_pages(expected_plan=last['plan_digest'],current_scope=last['scope_key'])),
        selected_content_bytes=sum(s['manifest']['source_byte_length'] for s in last['sources']),input_metadata_bytes=len(canonical(packet)))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--corpus',required=True);parser.add_argument('--benchmark',action='store_true');args=parser.parse_args()
    corpus=load_corpus(args.corpus)
    print(json.dumps(dict(type='header',scope=corpus['scope'],skills=len(corpus['packet']['catalog']['skills']),agents=len(corpus['packet']['catalog']['agents']),
        gold_digest=identity(corpus['suite']),cases=18,stages=24,timing='Warm process; schema/corpus setup excluded; all C08 metadata pages collected inside measured region; independent reference and transcript verification afterwards',
        memory='Python traced allocations only, fixture/source pool excluded; cached incremental excludes existing cache; current includes retained output; separate prime sample supplied',
        native_tokens=dict(status='UNAVAILABLE',input_tokens=None,output_tokens=None,cache_tokens=None))),flush=True)
    full_meta=None
    if args.benchmark:
        full_meta,full_measure=measured(corpus,packet_for(corpus,corpus['suite']['cases'][0],full=True))
        print(json.dumps(dict(type='full_baseline',measurement=full_measure,scope='Same full-all packet for every case; measured once, evaluated against each separate frozen gold')),flush=True)
    for case in corpus['suite']['cases']:
        if args.benchmark:
            packet=packet_for(corpus,case);cold,measurement=measured(corpus,packet);warm,warm_measure=measured(corpus,packet,cached=True)
            if cold['plan_digest']!=warm['plan_digest']:raise AssertionError('Cache changed prepared context')
            print(json.dumps(dict(type='case',case_id=case['case_id'],family=case['family'],split=case['split'],
                full_quality=evaluate(corpus,case,full_meta,full=True),selective_quality=evaluate(corpus,case,cold),cached_quality=evaluate(corpus,case,warm),
                selective=measurement,cached=warm_measure)),flush=True)
            continue
        packet=packet_for(corpus,case);host=WorkflowHost(corpus['contracts'],corpus['sources'],project_id=packet['task']['project_id'])
        meta,records=collect(host,packet);verify_metadata_records(records,meta);pages=verify_delivery(host,meta)
        print(json.dumps(dict(type='case',case_id=case['case_id'],family=case['family'],split=case['split'],quality=evaluate(corpus,case,meta),pages_verified=pages,
            context=host.performance_report()['context'],cache=host.performance_report()['cache'])),flush=True)
    print(json.dumps(dict(type='completion',status='COMPLETE',scope='Quality may be PARTIAL; collection/transcript completion is separate')),flush=True)


if __name__=='__main__':main()
