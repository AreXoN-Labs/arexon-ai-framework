"""Deterministic bundled data generation; no external skill source dependency."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

import test_packed_library as packed_fixture

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('original_library_builder',ROOT/'tools/pack_library.py')
builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)


class LibraryPackingTests(unittest.TestCase):
    def setUp(self):
        fixture=packed_fixture.PackedLibraryTests();fixture.setUp()
        self.entries=[{key:value for key,value in row.items() if key not in {'asset','byte_length'}} for row in fixture.rows]
        self.bodies={row['path']:record['text'].encode() for row,record in zip(fixture.rows,json.loads(fixture.assets['bundles/part-00.json'])['entries'])}
        self.reads=[]

    def read(self,path):
        self.reads.append(path)
        return self.bodies[path]

    def test_lossless_pack_is_deterministic_without_source_order_dependency(self):
        outputs,report=builder.assemble(self.entries,self.read)
        reversed_outputs,_=builder.assemble(list(reversed(self.entries)),self.read)
        self.assertEqual(outputs,reversed_outputs)
        self.assertEqual(len(outputs),9)
        self.assertEqual(report['specialist_skills'],2)
        self.assertEqual(report['agent_roles'],1)
        manifest=json.loads(outputs['catalog-v2.json'])
        recovered={}
        for path in manifest['assets']:
            recovered.update({row['id']:row['text'].encode() for row in json.loads(outputs[path])['entries']})
        self.assertEqual(recovered,{row['id']:self.bodies[row['path']] for row in self.entries})

    def test_invalid_source_metadata_fails_before_reader_is_called(self):
        for mutation in ('path','dependency','license'):
            rows=copy.deepcopy(self.entries)
            if mutation=='path':rows[0]['path']='../../outside'
            elif mutation=='dependency':rows[0]['requires']=['missing']
            else:rows[0]['license_expression']='UNKNOWN'
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):
                builder.assemble(rows,self.read)
        self.assertEqual(self.reads,[])

    def test_source_body_changes_and_contradictions_cannot_generate_success(self):
        key=self.entries[0]['path'];self.bodies[key]+=b'changed'
        with self.assertRaises(ValueError):builder.assemble(self.entries,self.read)

    def test_actual_owned_generation_is_idempotent_and_preserves_unrelated_file(self):
        outputs,_=builder.assemble(self.entries,self.read)
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp).resolve();keep=root/'keep.txt';keep.write_bytes(b'user-owned')
            first=builder.write_owned(outputs,root)
            self.assertEqual(first[-1],'catalog-v2.json')
            self.assertEqual(builder.write_owned(outputs,root),[])
            self.assertEqual(keep.read_bytes(),b'user-owned')
            for path,raw in outputs.items():self.assertEqual((root/path).read_bytes(),raw)

    def test_linked_generated_parent_cannot_write_outside_owned_root(self):
        outputs,_=builder.assemble(self.entries,self.read)
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp).resolve();root=base/'root';outside=base/'outside';root.mkdir();outside.mkdir()
            (root/'bundles').symlink_to(outside,target_is_directory=True)
            with self.assertRaises(ValueError):builder.write_owned(outputs,root)
            self.assertEqual(list(outside.iterdir()),[])
            self.assertFalse((root/'catalog-v2.json').exists())


if __name__=='__main__':unittest.main()
