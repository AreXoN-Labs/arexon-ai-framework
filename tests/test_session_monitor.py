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

if __name__=='__main__':unittest.main()
