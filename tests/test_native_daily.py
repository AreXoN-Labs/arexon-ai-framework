"""SOURCE adapter integration; C09-installed qualification is a separate suite."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('native_source_daily',ROOT/'tools/daily.py')
daily=importlib.util.module_from_spec(spec);spec.loader.exec_module(daily)


class NativeSourceHelpers(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve();self.app=ROOT/'src'

    def test_explicit_init_preserves_user_files_and_second_init_is_unchanged(self):
        keep=self.root/'user.txt';keep.write_bytes(b'preserve')
        self.assertEqual(daily.init_guidance(self.app,self.root)['status'],'APPLIED')
        before=(self.root/'guidance/catalog.json').read_bytes()
        self.assertEqual(daily.init_guidance(self.app,self.root)['status'],'UNCHANGED')
        self.assertEqual((self.root/'guidance/catalog.json').read_bytes(),before)
        self.assertEqual(keep.read_bytes(),b'preserve')
        rows=daily.project_catalog(self.root).rows()
        self.assertEqual(len(rows),1);self.assertTrue(rows[0]['mandatory'])

    def test_explicit_builtin_role_materialization_preserves_project_constraints(self):
        daily.init_guidance(self.app,self.root)
        result=daily.import_specialists(self.app,self.root,['agent-python-engineer'])
        self.assertEqual(result['status'],'APPLIED')
        rows={row['id']:row for row in daily.project_catalog(self.root).rows()}
        self.assertEqual(rows['agent-python-engineer']['kind'],'AGENT')
        self.assertTrue(rows['arexon-scope']['mandatory'])
        self.assertTrue(all(rows[key]['kind']=='SKILL' for key in rows['agent-python-engineer']['requires']))
        self.assertEqual(daily.import_specialists(self.app,self.root,['agent-python-engineer'])['status'],'UNCHANGED')

    def test_init_and_import_cannot_write_through_linked_project_guidance(self):
        with tempfile.TemporaryDirectory() as temp:
            outside=Path(temp).resolve()
            (self.root/'guidance').symlink_to(outside,target_is_directory=True)
            with self.assertRaises(ValueError):daily.init_guidance(self.app,self.root)
            self.assertEqual(list(outside.iterdir()),[])

    def test_native_auto_reuses_current_model_and_exposes_only_bootstrap_instructions(self):
        result=daily.auto_handoff(self.root,'Verify the native bundled library using the qualified local entry.',native=True)
        self.assertEqual(result['provider_api_calls'],0)
        self.assertEqual(result['model'],'INHERIT_CURRENT')
        self.assertIn('library domains',result['prompt'])
        self.assertIn('library import --selection',result['prompt'])
        self.assertLessEqual(len(result['prompt'].encode()),1000)

    def test_native_library_facade_uses_fixed_local_data_and_no_source_tree_body_lookup(self):
        library=daily.specialist_library(self.app)
        self.assertGreaterEqual(library.domains()['total'],340)
        library.materialize(['specialist-python'])
        self.assertGreater(library.statistics()['asset_reads'],0)
        self.assertEqual(library.describe('specialist-python')['entry']['origin'],'ORIGINAL')


if __name__=='__main__':unittest.main()
