"""Actual daily preparation against the accepted installed baseline."""
import importlib.util
import json
from pathlib import Path
import os
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('daily',ROOT/'tools/daily.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
class DailyTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.app=Path(os.environ['AREXON_BASELINE_APP']);d.admit(cls.app)
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.base=Path(self.temp.name).resolve();self.root=self.base/'source';self.root.mkdir();(self.root/'guide.md').write_text('Original guidance.\nPreserve boundaries.\n')
 def test_no_fixture_dependency_and_exact_original_pages(self):
  m=d.prepare(self.app,self.root,'Write a project usage note',['guide.md'],self.base/'job')
  body=json.loads((self.base/'job/context.json').read_bytes())
  packet=json.loads((self.base/'job/request.json').read_bytes())['packet']
  guide, = [source for source in packet['catalog']['sources'] if source['locator']=='guide.md']
  actual=b''.join(frame['text'].encode() for frame in body['frames'] if frame['source_id']==guide['record_id'])
  self.assertEqual(actual,(self.root/'guide.md').read_bytes())
  self.assertEqual(m['state'],'NOT_RUN')
  if (self.app/'arexon/library/rule-policy.json').is_file():
   self.assertEqual(body['selection_basis'],'HOST_CATALOG_DECISION')
   required=set(body['rules']['mandatory_ids'])
   self.assertIn('rule-permission-not-inferred',required)
   self.assertTrue(required<={skill['name'] for skill in packet['catalog']['skills']})
   self.assertGreater(m['instructions'],1)
  else:
   self.assertEqual(body['selection_basis'],'EXPLICIT_USER_GUIDANCE_NO_SIMULATED_AI')
   self.assertEqual(m['instructions'],1)
 def test_foreign_symlink_and_existing_output_are_preserved(self):
  outside=self.base/'outside';outside.write_text('keep');(self.root/'linked.md').symlink_to(outside)
  from arexon.contracts.validation import ContractError
  with self.assertRaises((ValueError,ContractError)):d.prepare(self.app,self.root,'Task',['linked.md'],self.base/'bad')
  self.assertFalse((self.base/'bad').exists());self.assertEqual(outside.read_text(),'keep')
  target=self.base/'job';target.mkdir();(target/'keep').write_text('user')
  with self.assertRaises(FileExistsError):d.prepare(self.app,self.root,'Task',['guide.md'],target)
  self.assertEqual((target/'keep').read_text(),'user')
 def test_explicit_external_state_parent_and_repeated_project_identity(self):
  parent=self.base/'private';parent.mkdir(mode=0o700)
  first=d.prepare(self.app,self.root,'First real task',['guide.md'],self.base/'one',state_parent=parent)
  second=d.prepare(self.app,self.root,'Second real task',['guide.md'],self.base/'two',state_parent=parent)
  self.assertEqual(first['state'],'METADATA_CONFIRMED');self.assertEqual(second['state'],'METADATA_CONFIRMED')
 def test_empty_duplicate_and_path_traversal_do_not_create_output(self):
  from arexon.contracts.validation import ContractError
  for task,paths in [('', ['guide.md']),('Task',['guide.md','guide.md']),('Task',['../outside'])]:
   with self.subTest(task=task,paths=paths):
    with self.assertRaises((ValueError,ContractError)):d.prepare(self.app,self.root,task,paths,self.base/'bad')
    self.assertFalse((self.base/'bad').exists())
    self.assertFalse((self.root/'guidance').exists())
 def test_existing_output_cannot_change_state_even_with_persistence(self):
  parent=self.base/'private';parent.mkdir(mode=0o700);out=self.base/'existing';out.mkdir()
  with self.assertRaises(FileExistsError):d.prepare(self.app,self.root,'Task',['guide.md'],out,state_parent=parent)
  self.assertEqual(list(parent.iterdir()),[])
 def test_missing_license_is_not_silently_declared_mit(self):
  with self.assertRaises(ValueError):d.prepare(self.app,self.root,'Task',['guide.md'],self.base/'bad',license_expression=None)
  self.assertFalse((self.base/'bad').exists())

class ReadOnlyExecTests(unittest.TestCase):
 def setUp(self):
  self.app=Path(os.environ['AREXON_BASELINE_APP'])
  owned=tempfile.TemporaryDirectory()
  self.addCleanup(owned.cleanup)
  self.base=Path(owned.name).resolve()
  self.root=self.base/'source';self.root.mkdir()
  (self.root/'guide.md').write_text('Read and report. Preserve the source.\n')

 def test_read_only_exec_records_the_wait_status_and_rejects_bad_requests_before_start(self):
  import hashlib
  import subprocess
  import sys
  bin_dir=self.base/'bin';bin_dir.mkdir()
  trace=self.base/'argv'
  native_input=self.base/'stdin'
  native=bin_dir/'codex'
  native.write_text('#!/bin/sh\nprintf "%s\\n" "$@" >> "$NATIVE_TRACE"\ncat > "$NATIVE_INPUT"\nexit 23\n')
  native.chmod(0o700)
  env=dict(os.environ,PATH=str(bin_dir)+os.pathsep+os.environ.get('PATH',''),NATIVE_TRACE=str(trace),NATIVE_INPUT=str(native_input))
  output=self.base/'job'
  command=[sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'--app',str(self.app),
           '--project-root',str(self.root),'codex','Review the project guide','--read-only-exec',
           '--output',str(output),'--guidance-license','MIT']
  with_instruction=command+['--instruction','guide.md']
  for invalid in (with_instruction+['--unknown-flag'],command,
                  command+['--instruction','missing.md']):
   result=subprocess.run(invalid,env=env,capture_output=True,check=False)
   self.assertNotEqual(result.returncode,0)
   self.assertFalse(trace.exists())
  result=subprocess.run(with_instruction,env=env,capture_output=True,check=False)
  self.assertEqual(result.returncode,23)
  manifest=(output/'manifest.json').read_bytes()
  prompt=json.loads(manifest)['prompt']
  self.assertEqual(native_input.read_bytes(),prompt.encode())
  self.assertEqual(trace.read_text().splitlines(),['exec','--json','--sandbox','read-only','-c','approval_policy="never"','-'])
  receipt=json.loads((output/'native-exit.json').read_bytes())
  self.assertEqual(receipt['status'],'EXITED')
  self.assertEqual(receipt['returncode'],23)
  self.assertEqual(receipt['manifest_sha256'],hashlib.sha256(manifest).hexdigest())
  self.assertEqual(receipt['prompt_sha256'],hashlib.sha256(prompt.encode()).hexdigest())
  self.assertNotIn(prompt,json.dumps(receipt))
  self.assertFalse(result.stdout)
  self.assertEqual(list(self.root.iterdir()),[self.root/'guide.md'])
  contents=trace.read_bytes()
  again=subprocess.run(with_instruction,env=env,capture_output=True,check=False)
  self.assertNotEqual(again.returncode,23)
  self.assertEqual(trace.read_bytes(),contents)

if __name__=='__main__':unittest.main()
