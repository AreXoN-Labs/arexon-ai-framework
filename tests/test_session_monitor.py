"""Session telemetry uses actual reported counters, never text/byte estimates."""
import importlib.util
from pathlib import Path
import unittest
import json
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('monitor',ROOT/'tools/session_monitor.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def line(kind,payload):return json.dumps(dict(type=kind,payload=payload)).encode()
class SessionMonitorTests(unittest.TestCase):
 def test_decoder_depth_error_becomes_invalid_log_record(self):
  from unittest.mock import patch
  with patch.object(m.json,'loads',side_effect=RecursionError), self.assertRaisesRegex(ValueError,'JSON nesting'):
   m.strict(b'{}')
 def test_counts_are_latest_totals_not_sum_and_cache_reasoning_are_subsets(self):
  x=m.SessionMonitor('thread-1');x.accept(line('session_meta',{'id':'thread-1'}));x.accept(line('turn_context',{'model':'same','effort':'high','approval_policy':'on-request','sandbox_policy':{'type':'workspace-write'}}))
  for n in (100,100,150):x.accept(line('event_msg',{'type':'token_count','info':{'total_token_usage':dict(input_tokens=n,cached_input_tokens=20,output_tokens=30,reasoning_output_tokens=10,total_tokens=n+30)}}))
  r=x.report();self.assertEqual(r['usage']['input_tokens'],150);self.assertEqual(r['usage']['reasoning_output_tokens'],10)
  self.assertEqual(r['settings']['effort'],'high');self.assertEqual(r['usage_scope'],'CODEX_REPORTED_SESSION_TOTAL')
 def test_unknown_counts_stay_unavailable_and_corrections_are_explicit(self):
  x=m.SessionMonitor('thread-1');x.accept(line('session_meta',{'id':'thread-1'}));r=x.report();self.assertIsNone(r['usage'])
  x.test_result('actual-test',0);x.correction('actual-fix');x.error('actual-error')
  self.assertEqual(x.report()['corrections'],1);self.assertEqual(x.report()['test_results'][0]['exit_code'],0)
 def test_foreign_malformed_decreasing_and_impossible_counters_reject(self):
  for bad in ({'id':'foreign'},{'id':False}):
   x=m.SessionMonitor('thread-1')
   with self.assertRaises(ValueError):x.accept(line('session_meta',bad))
  x=m.SessionMonitor('thread-1');x.accept(line('session_meta',{'id':'thread-1'}))
  with self.assertRaises(ValueError):x.accept(b'{"type":1,"type":2}')
 def test_context_manifest_and_error_bodies_do_not_leak_into_report(self):
  x=m.SessionMonitor('thread-1');x.context(skills=['skl-a'],agents=['agt-a'],instructions=2,context_bytes=400)
  x.accept(line('turn_context',{'model':'m','effort':'high','developer_instructions':'PRIVATE_PROMPT_CANARY'}))
  self.assertNotIn('PRIVATE_PROMPT_CANARY',json.dumps(x.report()));self.assertEqual(x.report()['context']['bytes'],400)
 def test_appserver_requests_keep_permissions_and_instructions_untouched(self):
  r=m.appserver_requests(cwd='/project',model='chosen',effort='high',prompt='task')
  self.assertEqual(r['start']['params'],{'cwd':'/project','model':'chosen'})
  self.assertEqual(r['turn_params']['effort'],'high');self.assertNotIn('sandbox',r['start']['params']);self.assertNotIn('baseInstructions',r['start']['params'])
 def test_impossible_totals_and_resets_permanently_invalidate(self):
  def frame(n,total):return line('event_msg',{'type':'token_count','info':{'total_token_usage':dict(input_tokens=n,cached_input_tokens=0,output_tokens=10,reasoning_output_tokens=0,total_tokens=total)}})
  for bad in (frame(20,999),frame(20,1),frame(5,15)):
   x=m.SessionMonitor('thread-1');x.accept(line('session_meta',{'id':'thread-1'}));x.accept(frame(10,20))
   with self.assertRaises(ValueError):x.accept(bad)
   self.assertEqual(x.report()['status'],'INVALIDATED');self.assertIsNone(x.report()['usage'])
 def test_bounded_file_snapshot_and_partial_tail_are_explicit(self):
  import tempfile
  with tempfile.TemporaryDirectory() as name:
   p=Path(name)/'session.jsonl';p.write_bytes(line('session_meta',{'id':'thread-1'})+b'\n'+b'{"partial":')
   r=m.observe_file(p,'thread-1');self.assertEqual(r['status'],'INCOMPLETE');self.assertFalse(r['complete_snapshot'])

 def test_settings_changes_and_later_unfinished_turn_never_match(self):
  def session():
   x=m.SessionMonitor('thread-1');x.accept(line('session_meta',{'id':'thread-1','base_instructions':{'text':'same'}}));x.instruction_pins.add('same')
   return x
  a=session();b=session()
  base=dict(model='model-y',effort='high',approval_policy='on-request',sandbox_policy={'type':'workspace-write'},cwd='/same')
  a.accept(line('turn_context',dict(base,model='model-x',effort='low')))
  for x in (a,b):x.accept(line('turn_context',base));x.accept(line('event_msg',{'type':'task_complete'}))
  self.assertEqual(m.compare_settings([a.report(),b.report()])['status'],'PARTIAL')
  c=session();c.accept(line('turn_context',base));c.accept(line('event_msg',{'type':'task_complete'}))
  self.assertEqual(m.compare_settings([b.report(),c.report()])['status'],'PASS_OBSERVED_SETTINGS_ONLY')
  c.accept(line('event_msg',{'type':'task_started'}))
  self.assertEqual(m.compare_settings([b.report(),c.report()])['status'],'PARTIAL')

 def test_future_effort_uses_observed_catalog_without_permission_overrides(self):
  import sys
  sys.path.insert(0,str(ROOT/'src'))
  from arexon.cli.models import normalize
  catalog=normalize([dict(slug='future-model',visibility='list',supported_reasoning_levels=[dict(effort='future-effort',description='Declared client value')])])
  r=m.appserver_requests(cwd='/project',model='future-model',effort='future-effort',prompt='Task',model_catalog=catalog)
  self.assertEqual(r['turn_params']['effort'],'future-effort')
  self.assertEqual(set(r['start']['params']),{'cwd','model'})
  with self.assertRaises(ValueError):m.appserver_requests(cwd='/project',model='future-model',effort='unknown',prompt='Task',model_catalog=catalog)

 def test_exact_job_turn_receipt_ignores_unrelated_completion_and_duplicate_prompt(self):
  import hashlib
  import tempfile
  prompt='Owner task text'
  match=hashlib.sha256(prompt.encode()).hexdigest()
  def event(kind,turn):
   return line('event_msg',dict(type=kind,turn_id=turn))
  def context(turn,cwd='/project'):
   return line('turn_context',dict(turn_id=turn,cwd=cwd))
  def message(text,*extra,**payload):
   content=[dict(type='input_text',text=part) for part in (text,*extra)]
   return line('response_item',dict(type='message',role='user',content=content,**payload))
  header=line('session_meta',dict(id='thread-1',thread_source='user',source='cli',cwd='/project'))
  first=[event('task_started','first'),context('first'),message(prompt)]
  second=[event('task_started','second'),context('second'),message('different'),event('task_complete','second')]
  cases=[
   ('COMPLETED',first+[event('task_complete','first')]+second,b''),
   ('ABORTED',first+[event('turn_aborted','first')],b''),
   ('UNKNOWN',first+second,b''),
   ('UNKNOWN',first+[event('task_complete','first')]+[event('task_started','third'),context('third'),message(prompt),event('task_complete','third')],b''),
   ('UNKNOWN',[message(prompt)]+second,b''),
   ('UNKNOWN',[first[0], context('first','/elsewhere'), first[2], event('task_complete','first')],b''),
   ('UNKNOWN',first+[context('first','/elsewhere'),context('first'),event('task_complete','first')],b''),
   ('UNKNOWN',first[:2]+[message(prompt,turn_id='another'),event('task_complete','first')],b''),
   ('UNKNOWN',first[:2]+[message(prompt,'extra owner input'),event('task_complete','first')],b''),
   ('UNKNOWN',first+[event('task_complete','first')],b'{"partial":'),
  ]
  with tempfile.TemporaryDirectory() as name:
   file=Path(name)/'session.jsonl'
   for expected,records,tail in cases:
    with self.subTest(expected=expected,records=len(records),tail=bool(tail)):
     file.write_bytes(b'\n'.join([header,*records])+b'\n'+tail)
     report=m.observe_file(file,'thread-1',job_prompt_sha256=match,job_project_root='/project')
     receipt=report['job_turn']
     self.assertEqual(receipt['status'],expected)
     self.assertEqual(receipt['turn_id'],None if expected=='UNKNOWN' else 'first')
     if any(b'elsewhere' in item for item in records):
      self.assertFalse(receipt['observed_prompt'])
     if expected!='UNKNOWN':
      self.assertEqual(receipt['terminal_event_sha256'],hashlib.sha256(records[3]+b'\n').hexdigest())
     self.assertNotIn(prompt,json.dumps(report))
   self.assertNotIn('job_turn',m.observe_file(file,'thread-1'))
   file.write_bytes(b'\n'.join([*first,event('task_complete','first'),header])+b'\n')
   report=m.observe_file(file,'thread-1',job_prompt_sha256=match,job_project_root='/project')
   self.assertEqual(report['job_turn']['status'],'UNKNOWN')


 def test_native_user_item_provenance_separates_instruction_frames_from_the_task(self):
  import hashlib
  import tempfile
  root='/project'
  turn='turn-1'
  prompt='Owner request exactly'
  def native_message(parts,*,turn_id=turn,outer_turn=None):
   content=[]; kinds=[]; metadata=[]
   for text,kind,role in parts:
    content.append(dict(type='input_text',text=text))
    kinds.append(kind);metadata.append(dict(provenance=dict(type=role)))
   return line('response_item',dict(type='message',role='user',content=content,**({} if outer_turn is None else {'turn_id':outer_turn}),
        internal_chat_message_metadata_passthrough=dict(turn_id=turn_id,content_item_kinds=kinds,
                                                       content_item_metadata=metadata)))
  header=line('session_meta',dict(id='thread-1',thread_source='user',source='cli',cwd=root))
  start=line('event_msg',dict(type='task_started',turn_id=turn))
  context=line('turn_context',dict(turn_id=turn,cwd=root))
  end=line('event_msg',dict(type='task_complete',turn_id=turn))
  frames=native_message([('Root fixture','agents_md.instructions','agents_md'),
                         ('Leaf fixture','agents_md.instructions','agents_md'),
                         ('Other environment','environments.environment_context','harness')])
  actual=native_message([(prompt,'user.text','user')])
  cases=[
   ([frames,actual],'COMPLETED',2),
   ([native_message([(prompt,'agents_md.instructions','agents_md')])],'UNKNOWN',None),
   ([native_message([(prompt,'user.text','user')],turn_id='another-turn')],'UNKNOWN',None),
   ([native_message([(prompt,'user.text','harness')])],'UNKNOWN',None),
   ([native_message([('Foreign frame','agents_md.instructions','agents_md')],
                    outer_turn='another-turn'),actual],'COMPLETED',None),
  ]
  with tempfile.TemporaryDirectory() as name:
   file=Path(name)/'session.jsonl'
   for events,expected,count in cases:
    with self.subTest(expected=expected,events=len(events)):
     file.write_bytes(b'\n'.join([header,start,context,*events,end])+b'\n')
     report=m.observe_file(file,'thread-1',job_prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                           job_project_root=root)
     self.assertEqual(report['job_turn']['status'],expected)
     native=report['job_turn']['native_instruction_observation']
     self.assertEqual(native['effective_source_coverage'],'UNKNOWN')
     observed=native['frames']
     self.assertEqual(None if observed is None else len(observed),count)
     if count:
      self.assertEqual([x['sha256'] for x in observed],
          [hashlib.sha256(x).hexdigest() for x in (b'Root fixture',b'Leaf fixture')])
      self.assertNotIn('Root fixture',json.dumps(native))

 def test_daily_observe_retains_legacy_metrics_and_rejects_non_object_manifest(self):
  import subprocess
  import sys
  import tempfile
  with tempfile.TemporaryDirectory() as name:
   job=Path(name)
   log=job/'session.jsonl'
   log.write_bytes(line('session_meta',{'id':'thread-1'})+b'\n')
   manifest=job/'manifest.json'
   manifest.write_text(json.dumps(dict(selected_skill_ids=[],selected_agent_ids=[],
                                      instructions=0,context_bytes=0,created_epoch_us=0)))
   command=[sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'observe',
            '--thread','thread-1','--session-log',str(log),'--job',name]
   result=subprocess.run(command,capture_output=True,check=True)
   self.assertNotIn('job_turn',json.loads(result.stdout))
   manifest.write_text('[]')
   output=job/'bad.json'
   result=subprocess.run(command+['--output',str(output)],capture_output=True,check=False)
   self.assertEqual(result.returncode,1)
   self.assertEqual(json.loads(result.stdout)['error_class'],'ValueError')
   self.assertFalse(output.exists())

if __name__=='__main__':unittest.main()
