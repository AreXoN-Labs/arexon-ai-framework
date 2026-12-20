"""Selective supplied context/cache observations; no FILE/native qualification."""
import copy
import io
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'examples'));sys.path.insert(0,str(ROOT/'tests'))
from arexon.cli import result_for
from arexon.cli.workflow import WorkflowHost
from arexon.contracts.validation import ContractError,canonical,identity
from arexon.performance import PerformanceMonitor
from arexon.workflows.selection import resolve_requirements
from test_bp05_mvp import fixture,host_fixture
from bp05_scalability import scenario,prepare,verify,verify_metadata_records,identifier,SIZES


class SelectionScaleTests(unittest.TestCase):
    def call(self,host,packet,args=None):
        return result_for(args or ['context','plan','--input','-'],None,workflow_host=host,workflow_stream=io.BytesIO(canonical(packet)))[0]

    def test_exact_duplicate_requests_coalesce_without_weakening_mandatory(self):
        c,p,s=scenario(10);d=p['instructions'][-1];d['mandatory']=False
        duplicate=copy.deepcopy(d);duplicate['mandatory']=True;p['instructions'].append(duplicate)
        host=WorkflowHost(c,s,project_id=p['task']['project_id']);response=self.call(host,p)
        self.assertEqual(response['exit_code'],0)
        instructions=[r for r in response['records'] if r['record_type']=='Instruction']
        context=next(r for r in response['records'] if r['record_type']=='ContextPlan')
        self.assertEqual([r['record_id'] for r in instructions],context['required_instruction_ids'])
        self.assertEqual(len(instructions),3)
        self.assertEqual(context['required_instruction_ids'],[d['instruction_id'] for d in p['instructions'][:3]])
        self.assertEqual(host.performance_report()['context']['duplicate_instruction_requests_removed'],1)

    def test_conflicting_duplicate_source_alias_and_page_parameters_reject(self):
        for field,value in (('page_bytes',2048),('instruction_id','ins-'+'f'*32),('artifact_id','art-'+'f'*32)):
            host,p=host_fixture();d=copy.deepcopy(p['instructions'][0]);d[field]=value;p['instructions'].append(d)
            self.assertNotEqual(self.call(host,p)['exit_code'],0)

    def test_selected_missing_descriptor_and_unselected_mandatory_source_cannot_drop(self):
        c,p,s=scenario(10);host=WorkflowHost(c,s,project_id=p['task']['project_id'])
        mandatory=p['instructions'][0]['source_id'];del s[mandatory]
        empty=WorkflowHost(c,s,project_id=p['task']['project_id']);self.assertNotEqual(self.call(empty,p)['exit_code'],0)
        p['instructions']=[p['instructions'][0]]
        self.assertNotEqual(self.call(host,p)['exit_code'],0)

    def test_cache_hit_and_input_drift_are_observed_with_new_pin(self):
        host,p=host_fixture();self.call(host,p);old=host.client_metadata();self.call(host,p)
        report=host.performance_report();self.assertEqual(report['cache']['HIT'],1);self.assertEqual(report['cache']['MISS'],1)
        p['context_seed']['config_digest']='sha256:'+'f'*64;self.call(host,p)
        self.assertNotEqual(old['plan_digest'],host.client_metadata()['plan_digest'])
        report=host.performance_report();self.assertEqual(report['cache']['INPUT_CHANGED'],1);self.assertEqual(report['cache']['MISS'],2)

    def test_source_pool_replacement_is_atomic_and_invalidates_cached_bytes(self):
        v,p,s=fixture();host=WorkflowHost(v['contracts'],s,project_id=p['task']['project_id']);self.call(host,p);old=host.client_metadata()
        host.replace_sources(dict(s));self.call(host,p)
        self.assertEqual(host.performance_report()['cache']['HIT'],1)
        with self.assertRaises(ContractError):host.replace_sources({next(iter(s)):bytearray(b'bad')})
        self.assertEqual(host.client_metadata()['plan_digest'],old['plan_digest'])
        host.replace_sources({next(iter(s)):b'changed bytes'})
        with self.assertRaises(ContractError):host.client_metadata()
        self.assertNotEqual(self.call(host,p)['exit_code'],0)
        self.assertIsNone(host.performance_report()['context'])
        self.assertEqual(host.performance_report()['cache']['SOURCES_CHANGED'],1)

    def test_source_refresh_and_rebound_metadata_produce_fresh_snapshot(self):
        import hashlib
        v,p,s=fixture();host=WorkflowHost(v['contracts'],s,project_id=p['task']['project_id']);self.call(host,p);old=host.client_metadata()
        raw=b'Fresh synthetic instruction\n'*80;source=p['subjects'][0]
        source.update(revision=2,digest='sha256:'+hashlib.sha256(raw).hexdigest(),byte_length=len(raw))
        p['catalog']['sources'][0].update(source);extension=p['catalog']['extensions'][0]
        extension['resources'][0].update(digest=source['digest'],byte_length=source['byte_length'])
        p['catalog']['artifacts'][0].update(digest=identity(extension),byte_length=len(canonical(extension)))
        p['acceptance']['checks'][0].update(subject_revision=2,expected_digest=source['digest'])
        p['acceptance']['source_set_digest']=identity([{k:source[k] for k in ('record_id','revision','digest')}])
        p['subjects'][1].update(digest=identity(p['acceptance']),byte_length=len(canonical(p['acceptance'])))
        host.replace_sources({source['record_id']:raw});self.assertEqual(self.call(host,p)['exit_code'],0)
        meta=host.client_metadata();self.assertNotEqual(old['plan_digest'],meta['plan_digest']);self.assertEqual(meta['sources'][0]['source_revision'],2)
        with self.assertRaises(ContractError):host.client_packet(expected_plan=old['plan_digest'],current_scope=old['scope_key'])

    def test_monitor_selection_bytes_counts_and_rejections_are_honest(self):
        c,p,s=scenario(10,duplicates=True);host=WorkflowHost(c,s,project_id=p['task']['project_id']);self.assertEqual(self.call(host,p)['exit_code'],0)
        report=host.performance_report();m=report['context']
        self.assertEqual((m['available_skills'],m['selected_skills'],m['available_agents'],m['selected_agents']),(10,3,1,1))
        self.assertEqual(m['canonical_request_metadata_bytes'],len(canonical(p)))
        self.assertEqual(m['declared_available_instruction_bytes'],sum(map(len,s.values())))
        self.assertEqual(m['verified_selected_content_bytes'],10240)
        self.assertEqual(m['before_selection_content_status'],'DECLARED_NOT_OBSERVED')
        self.assertEqual(report['requests']['OK'],1)
        self.call(host,p,['context','plan','--input','/PRIVATE_CANARY'])
        report=host.performance_report();self.assertEqual(report['requests']['total'],2);self.assertEqual(report['requests']['DENIED'],1)
        self.assertEqual(report['cache']['REQUEST_FAILED'],1);self.assertIsNone(report['context'])
        self.assertNotIn('PRIVATE_CANARY',canonical(report).decode());self.assertIsNone(report['tokens']['native_input_tokens'])

    def test_catalog_permutation_and_explicit_selection_preserve_identity(self):
        c,p,_=scenario(10);first=resolve_requirements(p['catalog'],p['requirements'],contracts=c,project_id=p['task']['project_id'])
        for values in p['catalog'].values():values.reverse()
        second=resolve_requirements(p['catalog'],p['requirements'],contracts=c,project_id=p['task']['project_id'])
        self.assertEqual(first,second)
        for mutation in ('missing','cycle','invalid_unselected'):
            bad=copy.deepcopy(p['catalog'])
            if mutation=='missing':bad['skills'][0]['dependencies']=['skl-'+'f'*32]
            elif mutation=='cycle':bad['skills'][0]['dependencies']=[bad['skills'][0]['record_id']]
            else:bad['extensions'][-1]['license_expression']='UNKNOWN'
            with self.assertRaises(ContractError):resolve_requirements(bad,p['requirements'],contracts=c,project_id=p['task']['project_id'])

    def test_deterministic_scaling_inputs_fit_closed_request_bound(self):
        for n in SIZES:
            _,p,_=scenario(n);_,again,_=scenario(n)
            self.assertEqual(identity(p),identity(again));self.assertLess(len(canonical(p)),1048576)
            self.assertEqual(len(p['catalog']['skills']),n)

    def test_full_and_selective_modes_keep_mandatory_and_dependency_oracle(self):
        c,p,s=scenario(10,duplicates=True)
        for full in (False,True):
            packet=copy.deepcopy(p)
            if full:packet['requirements']['skill_ids']=[r['record_id'] for r in packet['catalog']['skills']]
            host=WorkflowHost(c,s,project_id=p['task']['project_id']);m=prepare(host,packet)
            expected=[r['record_id'] for r in p['catalog']['skills']] if full else [identifier('skl',30000+i) for i in range(3)]
            src=list(s) if full else [p['catalog']['sources'][0]['record_id'],p['catalog']['sources'][-1]['record_id']]
            self.assertTrue(verify(host,m,expected,src)['mandatory_and_dependencies_present'])

    def test_unknown_measured_error_code_is_redacted_and_counted_as_failure(self):
        for code in ('PRIVATE_CANARY','OK'):
            m=PerformanceMonitor()
            def fail():raise ContractError(code)
            with self.assertRaises(ContractError):m.measure('operation.failed',fail)
            report=m.report();self.assertNotIn('PRIVATE_CANARY',canonical(report).decode())
            self.assertEqual(report['failed_measurements'],1)

    def test_raised_success_code_never_becomes_a_passing_request(self):
        class BadStream:
            def read(self,limit):raise ContractError('OK')
        host,_=host_fixture()
        value,_=result_for(['context','plan','--input','-'],None,workflow_host=host,workflow_stream=BadStream())
        self.assertEqual(value['outcome'],'FAILED');self.assertNotEqual(value['exit_code'],0)
        self.assertEqual(host.performance_report()['requests']['FAILED'],1)

    def test_equal_content_keeps_distinct_mandatory_sources_and_manifests(self):
        c,p,s=scenario(10);first=p['catalog']['sources'][0];other=p['catalog']['sources'][1]
        s[other['record_id']]=s[first['record_id']];other.update(digest=first['digest'],byte_length=first['byte_length'])
        extension=p['catalog']['extensions'][1];extension['resources'][0].update(digest=other['digest'],byte_length=other['byte_length'])
        p['catalog']['artifacts'][1].update(digest=identity(extension),byte_length=len(canonical(extension)))
        p['instructions'][2]['mandatory']=True
        p['acceptance']['source_set_digest']=identity(sorted([{k:r[k] for k in ('record_id','revision','digest')} for r in p['catalog']['sources']],key=lambda r:r['record_id']))
        p['subjects'][-1].update(digest=identity(p['acceptance']),byte_length=len(canonical(p['acceptance'])))
        host=WorkflowHost(c,s,project_id=p['task']['project_id']);m=prepare(host,p)
        self.assertEqual(m['content_equivalence'],[dict(source_digest=first['digest'],source_ids=[first['record_id'],other['record_id']])])
        self.assertEqual(m['instructions'],3);self.assertEqual(len({identity(x['manifest']) for x in m['sources']}),3)

    def test_catalog_planning_commands_need_no_instruction_bytes_and_never_launch(self):
        c,p,_=scenario(10);host=WorkflowHost(c,{},project_id=p['task']['project_id'])
        skills=self.call(host,p,['skills','validate','--input','-']);self.assertEqual(skills['exit_code'],0)
        self.assertEqual(len([r for r in skills['records'] if r['record_type']=='Skill']),10)
        plan=self.call(host,p,['agents','plan','--input','-']);self.assertEqual(plan['exit_code'],0)
        chosen={r['record_id'] for r in plan['records'] if r['record_type']=='Skill'}
        self.assertEqual(chosen,{identifier('skl',30000+i) for i in range(3)})
        agent=next(r for r in plan['records'] if r['record_type']=='Agent');self.assertEqual(agent['launch_state'],'METADATA_ONLY')
        self.assertIsNone(host.performance_report()['context']);self.assertEqual(host.performance_report()['requests']['OK'],2)
        self.assertNotEqual(self.call(host,p,['agents','plan','--input','-','--run','yes'])['exit_code'],0)

    def test_metadata_pagination_returns_every_record_and_rejects_stale_query(self):
        c,p,s=scenario(10);host=WorkflowHost(c,s,project_id=p['task']['project_id'])
        command=['context','plan','--input','-','--limit','2'];cursor=None;seen=[]
        while True:
            value=self.call(host,p,command+(['--cursor',cursor] if cursor else []));self.assertEqual(value['exit_code'],0)
            self.assertLessEqual(len(value['records']),2);seen.extend(value['records']);cursor=value['next_cursor']
            if cursor is None:break
        self.assertEqual(len(seen),6);self.assertEqual(len({r['record_id'] for r in seen}),6)
        first=self.call(host,p,command);cursor=first['next_cursor']
        self.assertNotEqual(self.call(host,p,['context','plan','--input','-','--limit','3','--cursor',cursor])['exit_code'],0)
        self.assertNotEqual(self.call(host,p,['skills','validate','--input','-','--limit','2','--cursor',cursor])['exit_code'],0)
        p['context_seed']['session_epoch']='new-session'
        self.assertNotEqual(self.call(host,p,command+['--cursor',cursor])['exit_code'],0)
        self.assertNotEqual(self.call(host,p,['context','plan','--input','-','--limit','129'])['exit_code'],0)

    def test_traced_retained_memory_is_distinct_from_peak_and_native_usage(self):
        kept=[];monitor=PerformanceMonitor(memory=True)
        monitor.measure('memory.retain',lambda:kept.append(bytearray(32768)))
        record=monitor.report()['operations'][0]
        self.assertGreaterEqual(record['python_traced_current_bytes'],32768)
        self.assertGreaterEqual(record['python_traced_peak_bytes'],record['python_traced_current_bytes'])
        self.assertIsNone(monitor.report()['tokens']['native_cache_tokens'])

    def test_collected_manifest_artifact_missing_or_changed_cannot_hide_behind_host_metadata(self):
        host,p=host_fixture();response=self.call(host,p);meta=host.client_metadata()
        verify_metadata_records(response['records'],meta)
        instruction=next(r for r in response['records'] if r['record_type']=='Instruction')
        for mutation in ('missing','digest','length','orphan'):
            records=copy.deepcopy(response['records']);artifact=next(r for r in records if r['record_id']==instruction['manifest_artifact_id'])
            if mutation=='missing':records.remove(artifact)
            elif mutation=='digest':artifact['digest']='sha256:'+'f'*64
            elif mutation=='length':artifact['byte_length']+=1
            else:records.append(copy.deepcopy(p['task']))
            with self.assertRaises(AssertionError):verify_metadata_records(records,meta)


if __name__=='__main__':unittest.main()
