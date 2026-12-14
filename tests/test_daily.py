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
  self.assertEqual(b''.join(f['text'].encode() for f in body['frames']),(self.root/'guide.md').read_bytes())
  self.assertEqual(m['state'],'NOT_RUN');self.assertEqual(m['instructions'],1)
  self.assertEqual(body['selection_basis'],'EXPLICIT_USER_GUIDANCE_NO_SIMULATED_AI')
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
  for task,paths in [('', ['guide.md']),('Task',['guide.md','guide.md']),('Task',['../outside'])]:
   from arexon.contracts.validation import ContractError
   with self.assertRaises((ValueError,ContractError)):d.prepare(self.app,self.root,task,paths,self.base/'bad')
   self.assertFalse((self.base/'bad').exists())
 def test_existing_output_cannot_change_state_even_with_persistence(self):
  parent=self.base/'private';parent.mkdir(mode=0o700);out=self.base/'existing';out.mkdir()
  with self.assertRaises(FileExistsError):d.prepare(self.app,self.root,'Task',['guide.md'],out,state_parent=parent)
  self.assertEqual(list(parent.iterdir()),[])
 def test_missing_license_is_not_silently_declared_mit(self):
  with self.assertRaises(ValueError):d.prepare(self.app,self.root,'Task',['guide.md'],self.base/'bad',license_expression=None)
  self.assertFalse((self.base/'bad').exists())

if __name__=='__main__':unittest.main()
