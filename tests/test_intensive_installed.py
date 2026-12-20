"""Actual admitted installed accounting/evaluation and FILE trace integration."""
import importlib.util,json,os,tempfile,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('intensive_daily',ROOT/'tools/daily.py');d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
class IntensiveInstalledTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.app=Path(os.environ['AREXON_BASELINE_APP']);d.admit(cls.app)
 def test_loaded_modules_match_installed_profile(self):
  import arexon.performance.accounting as a
  import arexon.performance.evaluation as e
  for module in (a,e):self.assertTrue(str(module.__file__).startswith(str(self.app)))
 def test_exact_cost_and_nested_reservations_in_admitted_runtime(self):
  from arexon.performance.accounting import BudgetPool,PriceSchedule,quote_usage
  pool=BudgetPool({'requests':3});pool.reserve('p',owner='host',limits={'requests':3});pool.reserve('c',owner='host',parent_id='p',limits={'requests':2});pool.reconcile('c',owner='host',outcome='FAILED',used={'requests':1});pool.reconcile('p',owner='host',outcome='SUCCEEDED',used={'requests':1});self.assertEqual(pool.report()['dimensions']['requests']['available_optional'],1)
  price=PriceSchedule(provider='fixture',model='fixture',currency='USD',version='v1',source_digest='sha256:'+'1'*64,effective_at_epoch_us=0,tokens_per_unit=1,uncached_input_micros=2,cached_input_micros=1,output_micros=5)
  quote=quote_usage(price,task_id='task',provider='fixture',model='fixture',observed_at_epoch_us=1,counters=dict(input_tokens=10,cached_input_tokens=4,output_tokens=3,reasoning_output_tokens=1,tool_calls=0),coverage_complete=True)
  self.assertEqual(quote['amount_micros'],31);self.assertEqual(quote['kind'],'ESTIMATED_CHARGE');self.assertIsNone(quote['invoice_reconciliation'])
 def test_actual_file_pages_trace_and_independent_effect_comparison(self):
  from arexon.performance.evaluation import CaseEvaluator
  from arexon.contracts import digest
  with tempfile.TemporaryDirectory() as name:
   base=Path(name).resolve();root=base/'project';root.mkdir();original=b'Original project guidance.\n';(root/'guide.md').write_bytes(original)
   manifest=d.prepare(self.app,root,'privateCanaryTask',['guide.md'],base/'job');context=(base/'job/context.json').read_bytes();frames=json.loads(context)['frames'];trace=(base/'job/trace.jsonl').read_bytes();self.assertNotIn(b'privateCanaryTask',trace);self.assertEqual(json.loads(trace.splitlines()[-1])['status'],'COMPLETE')
   evaluator=CaseEvaluator({'handoff':dict(version='v1',artifacts={'context':'sha256:'+manifest['context_sha256']},checks={'source':digest(original)})},source_version='fixture',environment_version='installed')
   packet=json.loads((base/'job/request.json').read_bytes())['packet']
   guide, = [source for source in packet['catalog']['sources'] if source['locator']=='guide.md']
   recovered=b''.join(f['text'].encode() for f in frames if f['source_id']==guide['record_id'])
   row=dict(pin=evaluator.case_pin('handoff'),artifacts={'context':context},checks={'source':recovered})
   self.assertEqual(evaluator.evaluate({'handoff':row})['status'],'PASS');row['checks']['source']=b'{"status":"PASS"}';self.assertEqual(evaluator.evaluate({'handoff':row})['status'],'FAIL')
if __name__=='__main__':unittest.main()
