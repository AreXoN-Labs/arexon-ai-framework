"""Actual CLI/FILE delivery of cited knowledge, symbols and history view."""
import importlib.util,os,json,tempfile,shutil,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('context_daily',ROOT/'tools/daily.py');d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
class ContextInstalledTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.app=Path(os.environ['AREXON_BASELINE_APP']);d.admit(cls.app)
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name).resolve();self.root=self.base/'project';self.root.mkdir();shutil.copytree(ROOT/'guidance',self.root/'guidance')
 def call(self,args):return subprocess.run([sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'--app',str(self.app),'--project-root',str(self.root)]+args,capture_output=True,timeout=30)
 def test_cited_guidance_and_recipient_context_via_actual_cli(self):
  p=self.call(['knowledge','independent review','--recipient','reviewer']);self.assertEqual(p.returncode,0,p.stdout+p.stderr);r=json.loads(p.stdout);self.assertEqual(r['recipient_id'],'reviewer');self.assertIn('project-quality',r['required_ids']);self.assertIsNone(r['answer']);self.assertGreater(len(r['records']),1)
 def test_final_returned_envelope_respects_boundary_or_rejects(self):
  from arexon.contracts.validation import canonical
  full=d.knowledge(self.root,'independent review');cap=len(canonical(full))-1
  try:r=d.knowledge(self.root,'independent review',max_bytes=cap)
  except ValueError:pass
  else:self.assertLessEqual(len(canonical(r)),cap)
  with self.assertRaises(ValueError):d.knowledge(self.root,'independent review',max_bytes=1)
 def test_python_symbols_are_metadata_and_escape_or_symlink_denied(self):
  (self.root/'code.py').write_text('raise RuntimeError("never executed")\n\ndef useful():\n    pass\n');p=self.call(['map','--source','code.py']);self.assertEqual(p.returncode,0,p.stdout+p.stderr);r=json.loads(p.stdout);self.assertEqual(r['execution'],'NOT_RUN');self.assertTrue(any(x.get('name')=='useful' for x in r['symbols']))
  (self.root/'link.py').symlink_to(self.root/'code.py');self.assertNotEqual(self.call(['map','--source','link.py']).returncode,0);self.assertNotEqual(self.call(['map','--source','../escape.py']).returncode,0)
 def test_history_cli_keeps_rules_and_originals_and_preserves_existing_output(self):
  project=d._catalog_project(self.root)['project_id'];rows=[]
  for key,role in [('old','ASSISTANT'),('rule','USER'),('latest','ASSISTANT')]:rows.append(dict(id=key,project_id=project,role=role,text=key,mandatory=False,active_constraint=False,tool_call_id=None,source_pins=[]))
  (self.root/'history.json').write_text(json.dumps(rows));output=self.base/'compact.json';p=self.call(['compact','--input','history.json','--output',str(output),'--max-bytes','5000']);self.assertEqual(p.returncode,0,p.stdout+p.stderr);r=json.loads(output.read_bytes());self.assertEqual(r['archive']['messages'],rows);self.assertTrue(any(x['id']=='rule' for x in r['messages']));self.assertIsNone(r['actual_token_savings']);before=output.read_bytes();self.assertNotEqual(self.call(['compact','--input','history.json','--output',str(output),'--max-bytes','5000']).returncode,0);self.assertEqual(output.read_bytes(),before)
if __name__=='__main__':unittest.main()
