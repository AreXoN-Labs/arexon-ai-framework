"""Installed catalog-guided FILE handoff; decisions here are test data, not AI."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('daily_catalog',ROOT/'tools/daily.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
class DailyCatalogTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.app=Path(os.environ['AREXON_BASELINE_APP']);d.admit(cls.app)
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.base=Path(self.temp.name).resolve();self.root=self.base/'source';self.root.mkdir()
  # Copy only the original fixture entries. Unregistered files are not ours
  # to overwrite when the current profile imports its bundled rules.
  manifest=self.root/'guidance/catalog.json'
  value=json.loads((ROOT/'guidance/catalog.json').read_bytes())
  value['entries']=[r for r in value['entries'] if r['id'] in {'project-quality','implementation','verification','independent-review'}]
  for row in value['entries']:
   target=self.root/row['path'];target.parent.mkdir(parents=True,exist_ok=True)
   shutil.copyfile(ROOT/row['path'],target)
  manifest.write_text(json.dumps(value))
 def choice(self,c,task='Implement code and independently review it'):
  from arexon.extensions.catalog import task_digest
  return dict(catalog_digest=c.digest,task_digest=task_digest(task),skills=['implementation'],agents=['independent-review'],confidence='HIGH',reason='Implement code and independently review it')
 def test_model_decision_retains_roles_dependencies_and_original_pages(self):
  c=d.project_catalog(self.root);selection=c.select(self.choice(c),task='Implement code and independently review it');m=d.prepare(self.app,self.root,'Implement code and independently review it',selection['paths'],self.base/'job',selection=selection)
  body=json.loads((self.base/'job/context.json').read_bytes());request=json.loads((self.base/'job/request.json').read_bytes())
  self.assertEqual(len(m['selected_agent_ids']),1)
  self.assertEqual(body['selection_basis'],'HOST_CATALOG_DECISION')
  agent, = request['packet']['catalog']['agents']
  self.assertEqual(agent['name'],'independent-review')
  self.assertEqual(agent['launch_state'],'METADATA_ONLY')
  self.assertEqual(len(request['proposal']['stages'][0]['required_guidance']),1)
  sources=request['packet']['catalog']['sources']
  paths={source['locator'] for source in sources}
  self.assertTrue(set(selection['paths'])<=paths)
  self.assertEqual(m['instructions'],len(sources))
  if (self.app/'arexon/library/rule-policy.json').is_file():
   self.assertTrue(paths-set(selection['paths']))
   self.assertTrue(all(path.startswith('guidance/rules/') for path in paths-set(selection['paths'])))
   self.assertIn('rule-permission-not-inferred',body['rules']['mandatory_ids'])
  else:
   self.assertEqual(paths,set(selection['paths']))
  for source in sources:
   actual=''.join(f['text'] for f in body['frames'] if f['source_id']==source['record_id'])
   self.assertEqual(actual,(self.root/source['locator']).read_text())
  self.assertEqual(m['state'],'NOT_RUN')
 def test_old_decision_and_changed_selected_source_are_rejected(self):
  c=d.project_catalog(self.root);decision=self.choice(c);selection=c.select(decision,task='Implement code and independently review it')
  (self.root/'guidance/verification.md').write_text('Changed guidance\n')
  with self.assertRaises(ValueError):d.project_catalog(self.root).select(decision,task='Implement code and independently review it')
  with self.assertRaises(ValueError):d.prepare(self.app,self.root,'Implement code and independently review it',selection['paths'],self.base/'bad',selection=selection)
  self.assertFalse((self.base/'bad').exists())
 def test_manifest_cannot_widen_host_guidance_root_or_follow_symlink(self):
  manifest=self.root/'guidance/catalog.json';data=json.loads(manifest.read_text());data['entries'][0]['path']='outside.md';(self.root/'outside.md').write_text('Keep')
  manifest.write_text(json.dumps(data))
  with self.assertRaises(ValueError):d.project_catalog(self.root)
  data['entries'][0]['path']='guidance/linked.md';manifest.write_text(json.dumps(data));(self.root/'guidance/linked.md').symlink_to(self.root/'outside.md')
  with self.assertRaises(Exception):d.project_catalog(self.root)
 def test_actual_process_discovery_and_invalid_decision_exit_codes(self):
  argv=[sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'--app',str(self.app),'--project-root',str(self.root)]
  r=subprocess.run(argv+['discover'],capture_output=True,timeout=30)
  self.assertEqual(r.returncode,0,r.stdout+r.stderr);catalog=json.loads(r.stdout);self.assertEqual(len(catalog['entries']),4)
  bad=self.base/'bad-decision.json';bad.write_text(json.dumps(dict(self.choice(d.project_catalog(self.root)),task_digest='sha256:'+'0'*64)))
  r=subprocess.run(argv+['prepare','Task B','--selection',str(bad),'--guidance-license','MIT','--output',str(self.base/'rejected')],capture_output=True,timeout=30)
  self.assertNotEqual(r.returncode,0);self.assertFalse((self.base/'rejected').exists())
  self.assertEqual(json.loads(r.stdout)['status'],'FAILED')
 def test_operator_import_preserves_project_and_refuses_malformed_metadata(self):
  from copy import deepcopy
  path=self.root/'guidance/catalog.json'
  original=json.loads(path.read_bytes())
  argv=[sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'--app',str(self.app),'--project-root',str(self.root)]
  operation=['library','import','--skill','specialist-python']
  def snapshot():
   return {item.relative_to(self.root):item.read_bytes() for item in self.root.rglob('*') if item.is_file()}
  for case in ('version','license','name','path','required_field'):
   with self.subTest(case=case):
    bad=deepcopy(original)
    if case=='version':bad['format_version']='999.0'
    if case=='license':del bad['license_expression']
    if case=='name':bad['entries'][0]['id']='Bad name'
    if case=='path':bad['entries'][0]['path']='outside.md'
    if case=='required_field':bad['entries'][0]['install']='fixture-denied'
    path.write_text(json.dumps(bad))
    before=snapshot()
    result=subprocess.run(argv+operation,capture_output=True,timeout=30)
    self.assertNotEqual(result.returncode,0)
    self.assertEqual(json.loads(result.stdout)['status'],'FAILED')
    self.assertEqual(snapshot(),before)
  source=self.root
  self.root=self.base/'owned-project';(self.root/'guidance').mkdir(parents=True)
  (self.root/'guidance/catalog.json').write_text(json.dumps(original))
  for entry in original['entries']:
   dest=self.root/entry['path'];dest.parent.mkdir(parents=True,exist_ok=True)
   dest.write_bytes((source/entry['path']).read_bytes())
  argv[-1]=str(self.root)
  before=snapshot()
  result=subprocess.run(argv+operation,capture_output=True,timeout=30)
  self.assertEqual(result.returncode,0,result.stdout+result.stderr)
  self.assertEqual(json.loads(result.stdout)['status'],'APPLIED')
  after=snapshot()
  self.assertTrue(set(before)<set(after))
  self.assertTrue(all(after[name]==data for name,data in before.items() if name!=Path('guidance/catalog.json')))
  result=subprocess.run(argv+operation,capture_output=True,timeout=30,check=True)
  self.assertEqual(json.loads(result.stdout)['status'],'UNCHANGED')
  self.assertEqual(snapshot(),after)

 def test_auto_inherits_model_and_never_grants_rights(self):
  h=d.auto_handoff(self.root,'Implement a trusted project change')
  self.assertEqual(h['provider_api_calls'],0);self.assertEqual(h['model'],'INHERIT_CURRENT');self.assertLessEqual(len(h['prompt'].encode()),1000)
 def test_new_source_modules_are_installed_and_inert(self):
  from arexon.context.memory import ProjectMemory
  from arexon.workflows.engine import WorkflowEngine,WorkItem,WorkResult
  from arexon.cli.models import normalize,select
  self.assertTrue(str(__import__('arexon.context.memory',fromlist=['']).__file__).startswith(str(self.app)))
  self.assertEqual(select(normalize([]))['mode'],'INHERIT_CURRENT')
if __name__=='__main__':unittest.main()
