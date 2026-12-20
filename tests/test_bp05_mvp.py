"""Supplied-source C08 workflow/packet/monitor tests, not installed CLI qualification."""
import copy
import io
import tracemalloc
from contextlib import ExitStack
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'examples'))
from arexon.contracts.validation import ContractError,canonical,identity
from arexon.cli import result_for
from arexon.cli.workflow import WorkflowHost
from arexon.performance import PerformanceMonitor
from arexon.workflows.selection import resolve_requirements
from arexon.readers.pages import TranscriptVerifier
from bp05_supplied_context import inputs


def fixture():
    v=inputs();v['catalog']['skills'][0]['requested_actions']=['metadata.read']
    instructions=[dict(source_id=x['instruction']['source_id'],instruction_id=x['instruction']['record_id'],artifact_id=x['artifact']['record_id'],mandatory=True,page_bytes=x['instruction']['page_bytes']) for x in v['instruction_inputs']]
    seed={k:x for k,x in v['context'].items() if k not in ('project_id','source_set_digest','bundle_digest')}
    packet=dict(format_version='1.0',task=v['task'],acceptance=v['acceptance'],subjects=v['subjects'],catalog=v['catalog'],
        requirements=dict(skill_ids=[],agent_id='AUTO',actions=['metadata.read']),instructions=instructions,
        context_seed=seed,context_id=v['context_id'])
    sources={x['instruction']['source_id']:x['raw'] for x in v['instruction_inputs']}
    return v,packet,sources


def host_fixture(memory=False):
    v,packet,sources=fixture();return WorkflowHost(v['contracts'],sources,project_id=v['task']['project_id'],monitor=PerformanceMonitor(memory=memory)),packet


class MVPWorkflowTests(unittest.TestCase):
    def call(self,host,packet,args):return result_for(args,None,workflow_host=host,workflow_stream=io.BytesIO(canonical(packet)))
    def reject(self,fn):
        with self.assertRaises(ContractError):fn()

    def test_existing_adapter_dispatches_prepare_task_context_and_views(self):
        host,packet=host_fixture()
        for args in (['task','prepare','--input','-','--criteria','-'],['task','show','--id',packet['task']['record_id'],'--input','-'],
                     ['context','plan','--input','-'],['context','show','--id',packet['context_id'],'--input','-']):
            value,text=self.call(host,packet,args);self.assertEqual(value['exit_code'],0)
            self.assertEqual(value['data_digest'],identity({k:value[k] for k in ('records','page','next_cursor')}))
            self.assertIn('supplied',text.lower())
        self.assertEqual(value['records'][0]['record_type'],'ContextPlan')
        self.assertEqual(value['records'][0]['required_coverage'],'UNKNOWN')

    def test_requirement_selection_is_declared_deterministic_and_never_a_grant(self):
        v,packet,_=fixture();r=resolve_requirements(packet['catalog'],packet['requirements'],contracts=v['contracts'],project_id=v['task']['project_id'])
        self.assertEqual(r['bundle']['selected_agent_ids'],[packet['catalog']['agents'][0]['record_id']])
        self.assertEqual(r['bundle']['source_ids'],packet['catalog']['skills'][0]['instruction_source_ids'])
        self.assertEqual(r['authority'],'NOT_ADMITTED')
        bad=copy.deepcopy(packet['requirements']);bad['actions']=['made.up.action']
        self.reject(lambda:resolve_requirements(packet['catalog'],bad,contracts=v['contracts'],project_id=v['task']['project_id']))

    def test_adapter_chain_uses_only_typed_response_pins(self):
        import hashlib
        host,packet=host_fixture()
        result,_=self.call(host,packet,['context','plan','--input','-'])
        plan=next(r for r in result['records'] if r['record_type']=='Artifact' and r['media_type']=='application/vnd.arexon.delivery-plan+json')
        instruction=next(r for r in result['records'] if r['record_type']=='Instruction')
        chunks=[]
        for ordinal in range(instruction['page_count']):
            value,_=self.call(host,packet,['read','page','--input','-','--instruction',instruction['record_id'],'--ordinal',str(ordinal),'--expected-plan',instruction['plan_digest']])
            self.assertEqual(value['exit_code'],0)
            page=value['page'];chunks.append(page['text'].encode())
            self.assertEqual(page['content_digest'],'sha256:'+hashlib.sha256(chunks[-1]).hexdigest())
            self.assertEqual(page['plan_digest'],instruction['plan_digest'])
        self.assertEqual(len(chunks),6)
        source=value['records'][0]
        self.assertEqual(source['digest'],'sha256:'+hashlib.sha256(b''.join(chunks)).hexdigest())
        handoff,_=self.call(host,packet,['task','handoff','--input','-','--adapter','codex','--expected-plan',plan['digest']])
        self.assertEqual(handoff['exit_code'],0)

    def test_client_packet_contains_exact_required_pages_and_unknown_native_delivery(self):
        host,packet=host_fixture();self.call(host,packet,['context','plan','--input','-'])
        meta=host.client_metadata();delivery=host.client_packet(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])
        verifiers={x['source_id']:TranscriptVerifier(x['manifest'],expected_plan=identity(x['manifest']),expected_scope=meta['scope_key'],current_scope=meta['scope_key']) for x in meta['sources']}
        count=0
        for frame in delivery.iter_pages(expected_plan=meta['plan_digest'],current_scope=meta['scope_key']):
            verifiers[frame['source_id']].accept(frame,current_scope=meta['scope_key']);count+=1
        self.assertEqual(count,6)
        for v in verifiers.values():self.assertEqual(v.finish(current_scope=meta['scope_key'])['client_delivery'],'UNKNOWN')
        self.assertEqual(meta['client_delivery'],'UNKNOWN')

    def test_read_page_uses_frozen_envelope_contract_and_fails_stale_plan(self):
        host,packet=host_fixture();self.call(host,packet,['context','plan','--input','-']);meta=host.client_metadata()
        instruction=packet['instructions'][0]['instruction_id'];manifest_pin=identity(meta['sources'][0]['manifest'])
        args=['read','page','--instruction',instruction,'--ordinal','0','--expected-plan',manifest_pin,'--input','-']
        value,_=self.call(host,packet,args);self.assertEqual(value['exit_code'],0)
        self.assertIn('content_digest',value['page']);self.assertNotIn('chunk_digest',value['page'])
        args[args.index(manifest_pin)]='sha256:'+'0'*64
        value,_=self.call(host,packet,args);self.assertNotEqual(value['exit_code'],0)

    def test_human_page_escapes_terminal_controls_but_json_preserves_exact_text(self):
        import hashlib
        v,packet,sources=fixture();raw=b'Original\x1b]52;c;CANARY\x07\n'
        source=packet['subjects'][0];source.update(digest='sha256:'+hashlib.sha256(raw).hexdigest(),byte_length=len(raw))
        packet['catalog']['sources'][0].update(source)
        extension=packet['catalog']['extensions'][0];extension['resources'][0].update(digest=source['digest'],byte_length=len(raw))
        packet['catalog']['artifacts'][0].update(digest=identity(extension),byte_length=len(canonical(extension)))
        packet['acceptance']['source_set_digest']=identity([{k:source[k] for k in ('record_id','revision','digest')}])
        packet['subjects'][1].update(digest=identity(packet['acceptance']),byte_length=len(canonical(packet['acceptance'])))
        sources[source['record_id']]=raw;host=WorkflowHost(v['contracts'],sources,project_id=v['task']['project_id'])
        self.call(host,packet,['context','plan','--input','-']);meta=host.client_metadata();pin=identity(meta['sources'][0]['manifest'])
        value,text=self.call(host,packet,['read','page','--instruction',packet['instructions'][0]['instruction_id'],'--ordinal','0','--expected-plan',pin,'--input','-'])
        self.assertEqual(value['page']['text'].encode(),raw);self.assertNotIn('\x1b',text);self.assertNotIn('\x07',text);self.assertIn('\\u001b',text)

    def test_handoff_is_inert_preview_with_exact_packet_digest(self):
        host,packet=host_fixture();self.call(host,packet,['context','plan','--input','-']);meta=host.client_metadata()
        result,_=self.call(host,packet,['task','handoff','--adapter','codex','--expected-plan',meta['plan_digest'],'--input','-'])
        self.assertEqual(result['exit_code'],0);artifact=result['records'][0]
        self.assertEqual(artifact['digest'],identity(host.client_metadata()))
        self.assertEqual(artifact['publication_state'],'TEMPORARY')

    def test_unknown_flags_effects_foreign_project_and_missing_required_bytes_reject(self):
        host,packet=host_fixture()
        for args in (['context','plan','--input','-','--apply','yes'],['agents','run','--input','-'],['context','plan','--input','/secret'],['context','plan','--input','-','--input','-']):
            result,_=self.call(host,packet,args);self.assertNotEqual(result['exit_code'],0)
        packet['task']['project_id']='prj-'+'f'*32;result,_=self.call(host,packet,['task','prepare','--input','-','--criteria','-']);self.assertNotEqual(result['exit_code'],0)
        v,packet,_=fixture();empty=WorkflowHost(v['contracts'],{},project_id=v['task']['project_id'])
        result,_=self.call(empty,packet,['context','plan','--input','-']);self.assertNotEqual(result['exit_code'],0)

    def test_monitor_reports_time_memory_and_counts_without_invented_tokens(self):
        host,packet=host_fixture(memory=True);self.call(host,packet,['context','plan','--input','-'])
        meta=host.client_metadata();instruction=next(r for r in meta['records'] if r['record_type']=='Instruction')
        self.call(host,packet,['read','page','--input','-','--instruction',instruction['record_id'],'--ordinal','0','--expected-plan',instruction['plan_digest']])
        self.call(host,packet,['task','handoff','--input','-','--adapter','codex','--expected-plan',meta['plan_digest']])
        report=host.performance_report()
        names={r['operation'] for r in report['operations']}
        self.assertTrue({'page.read','client.prepare','context.inspect'}<=names)
        self.assertGreater(len(report['operations']),2)
        for record in report['operations']:
            self.assertGreaterEqual(record['wall_ns'],0);self.assertGreaterEqual(record['process_cpu_ns'],0)
            self.assertIsNotNone(record['python_traced_peak_bytes'])
        self.assertEqual(report['context']['selected_skills'],1);self.assertEqual(report['context']['selected_agents'],1)
        self.assertGreater(report['context']['serialized_context_bytes'],0)
        self.assertIsNone(report['tokens']['native_input_tokens']);self.assertIsNone(report['tokens']['native_output_tokens']);self.assertIsNone(report['tokens']['native_cache_tokens'])

    def test_missing_workflow_host_does_not_activate_installed_dispatch(self):
        value,_=result_for(['context','plan','--input','-'],None)
        self.assertNotEqual(value['exit_code'],0)

    def test_existing_runtime_and_project_dispatch_are_preserved(self):
        observation=dict(os='SyntheticOS',architecture='synthetic',python_version='synthetic')
        for args in (['--help'],['--version'],['doctor','runtime'],['status','runtime'],['update','inspect']):
            value,_=result_for(args,observation)
            self.assertEqual(value['exit_code'],0);self.assertEqual(value['schema_version'],'2.0')
            self.assertEqual(value['data_digest'],identity({k:value[k] for k in ('records','page','next_cursor','runtime_observation')}))
        from unittest.mock import Mock
        project=Mock();project.run.return_value=({'sentinel':'existing project route'},'existing route')
        value,_=result_for(['task','decision','--input','-'],None,project_host=project)
        self.assertEqual(value,{'sentinel':'existing project route'});self.assertEqual(project.run.call_count,1)

    def test_stream_errors_and_cancellation_clear_stale_preparation(self):
        for error,code in ((OSError('PRIVATE_CANARY'),'UNAVAILABLE'),(KeyboardInterrupt(),'CANCELLED')):
            host,packet=host_fixture();self.call(host,packet,['context','plan','--input','-'])
            from unittest.mock import Mock
            stream=Mock();stream.read.side_effect=error
            value,text=result_for(['context','plan','--input','-'],None,workflow_host=host,workflow_stream=stream)
            self.assertEqual(value['outcome'],code);self.assertNotEqual(value['exit_code'],0)
            self.reject(host.client_metadata);self.assertIsNone(host.performance_report()['context'])
            self.assertNotIn('PRIVATE_CANARY',canonical(value).decode()+text)
        host,packet=host_fixture();self.call(host,packet,['context','plan','--input','-'])
        stream=Mock();stream.read.side_effect=ValueError('PRIVATE_CANARY')
        with self.assertRaises(ValueError):
            result_for(['context','plan','--input','-'],None,workflow_host=host,workflow_stream=stream)
        self.reject(host.client_metadata);self.assertIsNone(host.performance_report()['context'])

    def test_final_response_validation_failure_also_clears_preparation(self):
        from arexon.contracts.supplied import SuppliedContracts
        host,packet=host_fixture();self.call(host,packet,['context','plan','--input','-'])
        original=SuppliedContracts.record
        def reject_envelope(contracts,record,kind):
            if kind=='OperationEnvelope':raise ContractError('INCOMPLETE')
            return original(contracts,record,kind)
        with patch.object(SuppliedContracts,'record',reject_envelope):
            self.reject(lambda:self.call(host,packet,['context','plan','--input','-']))
        self.reject(host.client_metadata);self.assertIsNone(host.performance_report()['context'])

    def test_returned_page_source_never_aliases_cached_source_metadata(self):
        host,packet=host_fixture();self.call(host,packet,['context','plan','--input','-']);meta=host.client_metadata()
        delivery=host.client_packet(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])
        pin=identity(meta['sources'][0]['manifest']);key=packet['instructions'][0]['instruction_id']
        frame,source=delivery.instruction_page(key,0,expected_manifest=pin,current_scope=meta['scope_key']);expected=copy.deepcopy(source)
        source['digest']='sha256:'+'0'*64
        again,source2=delivery.instruction_page(key,0,expected_manifest=pin,current_scope=meta['scope_key'])
        self.assertEqual(source2,expected);self.assertEqual(frame,again);self.assertEqual(host.client_metadata(),meta)
        self.reject(lambda:delivery.instruction_page(key,0,expected_manifest=pin,current_scope='sha256:'+'f'*64))

    def test_selective_packet_does_not_load_or_send_unselected_library_content(self):
        v,packet,sources=fixture();catalog=packet['catalog']
        source=copy.deepcopy(catalog['sources'][0]);source.update(record_id='src-'+'b'*32,locator='unrelated.md')
        extension=copy.deepcopy(catalog['extensions'][0]);extension.update(record_id='ext-'+'b'*32,name='unused-extension',artifact_id='art-'+'b'*32,provenance_source_ids=[source['record_id']])
        extension['resources'][0]['path']=source['locator']
        artifact=copy.deepcopy(catalog['artifacts'][0]);artifact.update(record_id=extension['artifact_id'],digest=identity(extension),byte_length=len(canonical(extension)),source_ids=[source['record_id']])
        skill=copy.deepcopy(catalog['skills'][0]);skill.update(record_id='skl-'+'b'*32,name='unused-skill',description='UNSELECTED_LIBRARY_CANARY',extension_id=extension['record_id'],instruction_source_ids=[source['record_id']],requested_actions=['runtime.inspect'])
        agent=copy.deepcopy(catalog['agents'][0]);agent.update(record_id='agt-'+'b'*32,name='unused-agent',extension_id=extension['record_id'],skill_ids=[skill['record_id']])
        for key,value in (('sources',source),('extensions',extension),('artifacts',artifact),('skills',skill),('agents',agent)):catalog[key].append(value)
        packet['instructions'].append(dict(source_id=source['record_id'],instruction_id='ins-'+'b'*32,artifact_id='art-'+'c'*32,mandatory=False,page_bytes=1024))
        # No raw bytes for the unselected resource are supplied at all.
        host=WorkflowHost(v['contracts'],sources,project_id=v['task']['project_id'])
        result,_=self.call(host,packet,['context','plan','--input','-']);self.assertEqual(result['exit_code'],0)
        meta=host.client_metadata();self.assertNotIn('UNSELECTED_LIBRARY_CANARY',canonical(meta).decode())
        self.assertEqual(meta['selected_skills'],1);self.assertEqual(meta['selected_agents'],1)
        self.assertNotIn(source['record_id'],[r['record_id'] for r in meta['records']])

    def test_delivery_identity_binds_task_data_exclusions_and_requirement_changes(self):
        v,packet,sources=fixture();raw=b'Ordinary task data'
        import hashlib
        source=copy.deepcopy(packet['subjects'][0]);source.update(record_id='src-'+'c'*32,locator='data.md',digest='sha256:'+hashlib.sha256(raw).hexdigest(),byte_length=len(raw))
        packet['subjects'].append(source);packet['task']['source_ids'].append(source['record_id']);sources[source['record_id']]=raw
        packet['acceptance']['source_set_digest']=identity(sorted([{k:s[k] for k in ('record_id','revision','digest')} for s in packet['subjects'] if s['record_type']=='Source'],key=lambda x:x['record_id']))
        packet['subjects'][1].update(digest=identity(packet['acceptance']),byte_length=len(canonical(packet['acceptance'])))
        host=WorkflowHost(v['contracts'],sources,project_id=v['task']['project_id']);self.call(host,packet,['context','plan','--input','-']);before=host.client_metadata()
        packet['instructions'].append(dict(source_id=source['record_id'],instruction_id='ins-'+'c'*32,artifact_id='art-'+'c'*32,mandatory=False,page_bytes=1024))
        self.call(host,packet,['context','plan','--input','-']);after=host.client_metadata()
        self.assertNotEqual(before['plan_digest'],after['plan_digest'])
        self.reject(lambda:host.client_packet(expected_plan=before['plan_digest'],current_scope=before['scope_key']))
        packet['requirements']['actions']=[];self.call(host,packet,['context','plan','--input','-']);changed=host.client_metadata()
        self.assertNotEqual(after['plan_digest'],changed['plan_digest'])

    def test_changed_input_invalidates_cached_packet_and_rejected_request_clears_it(self):
        host,packet=host_fixture();self.call(host,packet,['context','plan','--input','-']);old=host.client_metadata()
        packet['task']['title']='Different task'
        result,_=self.call(host,packet,['context','plan','--input','-']);self.assertEqual(result['exit_code'],0)
        new=host.client_metadata();self.assertNotEqual(old['plan_digest'],new['plan_digest'])
        self.reject(lambda:host.client_packet(expected_plan=old['plan_digest'],current_scope=old['scope_key']))
        self.call(host,packet,['context','plan','--input','/not-allowed'])
        self.reject(host.client_metadata)
        self.assertIsNone(host.performance_report()['context'])

    def test_unknown_optional_source_reference_is_not_silently_excluded(self):
        host,packet=host_fixture();packet['instructions'].append(dict(source_id='src-'+'f'*32,instruction_id='ins-'+'f'*32,artifact_id='art-'+'f'*32,mandatory=False,page_bytes=1024))
        value,_=self.call(host,packet,['context','plan','--input','-']);self.assertNotEqual(value['exit_code'],0)

    def test_malformed_oversized_input_and_private_arguments_have_bounded_errors(self):
        host,packet=host_fixture()
        for raw in (b'{"task":1,"task":2}',b' '*1048577,b'{}'):
            value,text=result_for(['context','plan','--input','-'],None,workflow_host=host,workflow_stream=io.BytesIO(raw))
            self.assertNotEqual(value['exit_code'],0)
        value,text=self.call(host,packet,['context','plan','--input','/PRIVATE_CANARY'])
        self.assertNotIn('PRIVATE_CANARY',canonical(value).decode()+text)

    def test_whole_preparation_uses_no_files_network_process_state_or_registry(self):
        host,packet=host_fixture();raw=canonical(packet)
        def denied(*a,**k):raise AssertionError('Unexpected external IO')
        with ExitStack() as stack:
            for name in ('builtins.open','io.open','os.open','pathlib.Path.open','socket.socket','subprocess.Popen','arexon.contracts.validation.registry'):
                stack.enter_context(patch(name,side_effect=denied))
            stack.enter_context(patch.dict(sys.modules,{'sqlite3':None,'ctypes':None}))
            value,_=result_for(['context','plan','--input','-'],None,workflow_host=host,workflow_stream=io.BytesIO(raw))
            self.assertEqual(value['exit_code'],0)


class MonitorTests(unittest.TestCase):
    def test_failed_operation_is_measured_without_private_exception_text(self):
        monitor=PerformanceMonitor()
        def fail():raise ContractError('DRIFT')
        with self.assertRaises(ContractError):monitor.measure('source.check',fail)
        record=monitor.report()['operations'][0];self.assertEqual(record['status'],'DRIFT');self.assertGreaterEqual(record['wall_ns'],0)

    def test_external_tracing_is_preserved_and_memory_is_unavailable(self):
        tracemalloc.start()
        try:
            monitor=PerformanceMonitor(memory=True);monitor.measure('operation.test',lambda:None)
            self.assertTrue(tracemalloc.is_tracing())
            record=monitor.report()['operations'][0]
            self.assertIsNone(record['python_traced_peak_bytes']);self.assertEqual(record['memory_scope'],'EXTERNAL_TRACING_ACTIVE')
            self.assertTrue(record['timing_with_tracing'])
        finally:tracemalloc.stop()

    def test_tracing_overhead_is_marked_even_without_memory_sampling_or_when_busy(self):
        tracemalloc.start()
        try:
            m=PerformanceMonitor(memory=False);m.measure('external',lambda:None)
            self.assertTrue(m.report()['operations'][0]['timing_with_tracing'])
        finally:tracemalloc.stop()
        outer=PerformanceMonitor(memory=True);inner=PerformanceMonitor(memory=True)
        outer.measure('outer',lambda:inner.measure('inner',lambda:None))
        self.assertTrue(inner.report()['operations'][0]['timing_with_tracing'])
        self.assertEqual(inner.report()['operations'][0]['memory_scope'],'MONITOR_BUSY')

    def test_tracing_start_failure_does_not_leave_monitor_lock_held(self):
        with patch('arexon.performance.tracemalloc.start',side_effect=RuntimeError('tracing unavailable')):
            m=PerformanceMonitor(memory=True);m.measure('first',lambda:None)
            self.assertIsNone(m.report()['operations'][0]['python_traced_peak_bytes'])
        other=PerformanceMonitor(memory=True);other.measure('second',lambda:None)
        self.assertIsNotNone(other.report()['operations'][0]['python_traced_peak_bytes'])

    def test_report_is_detached_and_has_no_native_or_estimated_token_claim(self):
        monitor=PerformanceMonitor();monitor.measure('operation.test',lambda:None);report=monitor.report()
        report['operations'][0]['wall_ns']=-1
        self.assertGreaterEqual(monitor.report()['operations'][0]['wall_ns'],0)
        self.assertIsNone(report['tokens']['native_input_tokens']);self.assertNotIn('estimated_tokens',report['tokens'])

    def test_full_monitor_refuses_more_work_without_silent_sample_loss(self):
        monitor=PerformanceMonitor(sample_limit=1);monitor.measure('first',lambda:None);called=[]
        with self.assertRaises(ContractError):monitor.measure('second',lambda:called.append(1))
        self.assertEqual(called,[]);self.assertEqual(len(monitor.report()['operations']),1)


if __name__=='__main__':unittest.main()
