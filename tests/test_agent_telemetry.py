"""Child-session accounting is observed per node, never an assumed disjoint sum."""
import importlib.util,json,tempfile,unittest,os
from unittest.mock import patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('agent_monitor',ROOT/'tools/session_monitor.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def event(kind,payload):return json.dumps(dict(type=kind,payload=payload)).encode()+b'\n'
def log(thread,cwd,parent=None,children=(),total=10):
 raw=event('session_meta',dict(id=thread,cwd=cwd,parent_thread_id=parent))
 raw+=event('turn_context',dict(model='model',effort='high',cwd=cwd))
 for child in children:raw+=event('event_msg',dict(type='item_completed',item=dict(type='SubAgentActivity',kind='started',agent_thread_id=child)))
 raw+=event('event_msg',dict(type='token_count',info=dict(total_token_usage=dict(input_tokens=total,cached_input_tokens=2,output_tokens=3,reasoning_output_tokens=1,total_tokens=total+3))))
 return raw+event('event_msg',dict(type='task_complete'))
class AgentTelemetryTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name).resolve();self.logs=self.base/'logs';self.logs.mkdir();self.project=str(self.base/'project');self.a='aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa';self.b='bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb'
 def write(self,key,raw):
  p=self.logs/('rollout-'+key+'.jsonl');p.write_bytes(raw);return p
 def tree(self,parent):return m.observe_tree(parent,self.a,log_root=self.logs,project_root=self.project)
 def test_actual_child_counters_kept_without_unknown_overlap_sum(self):
  parent=self.write(self.a,log(self.a,self.project,children=[self.b]));self.write(self.b,log(self.b,self.project,parent=self.a,total=7));r=self.tree(parent)
  self.assertEqual(len(r['sessions']),2);self.assertIsNone(r['aggregate_usage']);self.assertEqual(r['sessions'][self.b]['usage']['input_tokens'],7);self.assertEqual(r['status'],'PARTIAL_UNKNOWN_OVERLAP')
 def test_missing_child_and_cross_project_are_explicit_without_disclosure(self):
  parent=self.write(self.a,log(self.a,self.project,children=[self.b]));r=self.tree(parent);self.assertIn(self.b,r['unavailable'])
  self.write(self.b,log(self.b,'other-project',parent=self.a));r=self.tree(parent);self.assertNotIn(self.b,r['sessions']);self.assertNotIn('other-project',json.dumps(r))
 def test_false_parent_and_symlink_are_rejected(self):
  parent=self.write(self.a,log(self.a,self.project,children=[self.b]));self.write(self.b,log(self.b,self.project,parent='wrong'));self.assertNotIn(self.b,self.tree(parent)['sessions'])
  p=self.logs/('rollout-'+self.b+'.jsonl');p.unlink();p.symlink_to(parent);self.assertNotIn(self.b,self.tree(parent)['sessions'])
 def test_user_text_does_not_authorize_child_log_discovery(self):
  raw=log(self.a,self.project)+event('event_msg',dict(type='user_message',message=json.dumps({'agent_thread_id':self.b})));r=self.tree(self.write(self.a,raw));self.assertEqual(set(r['sessions']),{self.a})
 def test_forked_native_child_excludes_copied_parent_history(self):
  parent=self.write(self.a,log(self.a,self.project,children=[self.b]))
  header=json.loads(event('session_meta',dict(id=self.b,cwd=self.project,parent_thread_id=self.a,history_mode='paginated',subagent_history_start_ordinal=3)))
  inherited=json.loads(event('session_meta',dict(id=self.a,cwd=self.project)))
  huge=json.loads(event('event_msg',dict(type='token_count',info=dict(total_token_usage=dict(input_tokens=999,cached_input_tokens=0,output_tokens=0,reasoning_output_tokens=0,total_tokens=999)))))
  own=[json.loads(line) for line in log(self.b,self.project,parent=self.a,total=7).splitlines()][1:]
  rows=[header,inherited,huge]+own
  for ordinal,row in enumerate(rows):row['ordinal']=ordinal
  self.write(self.b,b''.join(json.dumps(row).encode()+b'\n' for row in rows));r=self.tree(parent)
  self.assertEqual(r['sessions'][self.b]['usage']['input_tokens'],7)
 def test_foreign_header_is_rejected_before_body_consumption(self):
  parent=self.write(self.a,log(self.a,self.project,children=[self.b]));child=self.write(self.b,log(self.b,'other-project',parent=self.a));header_size=child.read_bytes().index(b'\n')+1;original=os.read;read_bytes=[]
  def spy(fd,count):
   raw=original(fd,count)
   if os.fstat(fd).st_ino==child.stat().st_ino:read_bytes.append(len(raw))
   return raw
  with patch.object(os,'read',side_effect=spy):r=self.tree(parent)
  self.assertNotIn(self.b,r['sessions']);self.assertEqual(sum(read_bytes),header_size)
 def test_failed_parses_still_charge_attempt_and_byte_reservations(self):
  c='cccccccc-cccc-cccc-cccc-cccccccccccc';parent=self.write(self.a,log(self.a,self.project,children=[self.b,c]));self.write(self.b,b'invalid\n');self.write(c,b'invalid\n')
  r=m.observe_tree(parent,self.a,log_root=self.logs,project_root=self.project,max_nodes=2)
  self.assertEqual(r['attempted_nodes'],2);self.assertEqual(r['log_snapshot_bytes'],parent.stat().st_size+8);self.assertIn(c,r['unavailable'])
 def test_ancestor_swap_cannot_redirect_anchored_leaf_read(self):
  parent=self.write(self.a,log(self.a,self.project,children=[self.b]));date=self.logs/'2026/12/14';date.mkdir(parents=True);leaf='rollout-'+self.b+'.jsonl';(date/leaf).write_bytes(log(self.b,self.project,parent=self.a,total=7))
  outside=self.base/'outside';outside.mkdir();(outside/leaf).write_bytes(log(self.b,self.project,parent=self.a,total=99));original=os.open;swapped=[]
  def race(path,flags,*args,**kwargs):
   if path==leaf and not swapped:
    date.rename(date.with_name('old'));date.symlink_to(outside,target_is_directory=True);swapped.append(True)
   return original(path,flags,*args,**kwargs)
  with patch.object(m.os if hasattr(m,'os') else os,'open',side_effect=race):r=self.tree(parent)
  self.assertTrue(swapped);self.assertEqual(r['sessions'][self.b]['usage']['input_tokens'],7)
 def test_invalid_thread_closes_the_opened_descriptor(self):
  closed=[]
  with patch.object(os,'open',return_value=91),patch.object(os,'close',side_effect=closed.append):
   with self.assertRaises(ValueError):m.observe_file('ignored','')
  self.assertEqual(closed,[91])
 def test_budget_and_duplicate_paths_do_not_produce_green(self):
  parent=self.write(self.a,log(self.a,self.project,children=[self.b]));self.write(self.b,log(self.b,self.project,parent=self.a));r=m.observe_tree(parent,self.a,log_root=self.logs,project_root=self.project,max_nodes=1);self.assertIn(self.b,r['unavailable']);self.assertNotEqual(r['status'],'PASS')
  self.write('copy-'+self.b,log(self.b,self.project,parent=self.a));self.assertNotIn(self.b,self.tree(parent)['sessions'])
if __name__=='__main__':unittest.main()
