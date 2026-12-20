"""Conservative history views retain rules, citations and complete tool pairs."""
from pathlib import Path
import sys,unittest,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from arexon.context.compaction import compact_history
SCOPE='sha256:'+'1'*64
class HistoryCompactionTests(unittest.TestCase):
 def msg(self,key,role='ASSISTANT',**kw):return dict(id=key,project_id='p',role=role,text=key*20,mandatory=False,active_constraint=False,tool_call_id=None,source_pins=[],**kw)
 def runplan(self,rows,**kw):return compact_history(rows,project_id='p',current_scope=SCOPE,byte_limit=5000,**kw)
 def test_late_user_rules_and_active_constraints_survive_while_old_progress_drops(self):
  rows=[self.msg('old'),self.msg('instruction','USER'),self.msg('ordinary'),self.msg('rule'),self.msg('latest')];rows[3]['active_constraint']=True
  r=self.runplan(rows,retain_last=1);self.assertEqual(r['status'],'READY');self.assertEqual([x['id'] for x in r['messages']],['instruction','rule','latest']);self.assertEqual(json.loads(r['archive'])['messages'],rows)
 def test_tool_pairs_and_cited_evidence_survive(self):
  rows=[self.msg('call'),self.msg('result','TOOL'),self.msg('cite'),self.msg('last')];rows[0]['tool_call_id']='tool1';rows[1]['tool_call_id']='tool1';pin=dict(source_id='s',revision=1,digest='sha256:'+'2'*64);rows[2]['source_pins']=[pin]
  r=self.runplan(rows,retain_last=1,current_sources=[pin]);self.assertEqual(len(r['messages']),4)
 def test_unpaired_tool_is_incomplete_not_green(self):
  rows=[self.msg('result','TOOL')];rows[0]['tool_call_id']='missing';self.assertEqual(self.runplan(rows)['status'],'INCOMPLETE')
 def test_required_context_over_budget_blocks_without_truncating(self):
  r=compact_history([self.msg('rule','USER')],project_id='p',current_scope=SCOPE,byte_limit=1);self.assertEqual(r['status'],'BLOCKED');self.assertIsNone(r['messages']);self.assertIsNone(r['actual_token_savings'])
 def test_cross_project_stale_pin_and_invalid_roles_reject(self):
  for field,value in [('project_id','other'),('role','EXECUTE')]:
   row=self.msg('x');row[field]=value
   with self.assertRaises(ValueError):self.runplan([row])
  row=self.msg('x');row['source_pins']=[dict(source_id='unknown',revision=1,digest='sha256:'+'3'*64)]
  with self.assertRaises(ValueError):self.runplan([row])
 def test_deterministic_detached_archive_and_cache_identity(self):
  rows=[self.msg('old'),self.msg('last')];a=self.runplan(rows,retain_last=1);b=self.runplan(rows,retain_last=1);self.assertEqual(a,b);a['messages'][0]['text']='changed';self.assertEqual(rows[1]['text'],'last'*20)
  c=compact_history(rows,project_id='p',current_scope='sha256:'+'4'*64,byte_limit=5000,retain_last=1);self.assertNotEqual(c['context_key'],b['context_key'])
if __name__=='__main__':unittest.main()
