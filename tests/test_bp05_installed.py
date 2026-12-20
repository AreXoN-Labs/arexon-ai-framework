"""Installed trusted-local CLI tests; synthetic owned fixtures, no model claims."""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]

class InstalledWorkflowTests(unittest.TestCase):
    def setUp(self):
        fixture=Path(os.environ['AREXON_BP05_FIXTURE'])
        request=fixture/'request.json'
        self.assertTrue(request.resolve()==request and request.is_file() and request.stat().st_size<=1048576)
        self.request=json.loads(request.read_bytes())
        self.temp=tempfile.TemporaryDirectory(dir=os.environ['AREXON_TEST_TEMP']);self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name).resolve();self.root=self.base/'source';self.root.mkdir()
        parent=self.base/'owned';parent.mkdir(mode=0o700);self.state=parent/'state'
        self.app=Path(os.environ['AREXON_BP05_APP'])
        self.sources=self.request['packet']['catalog']['sources']
        self.raw={}
        for source in self.sources:
            locator=source['locator']
            self.assertTrue(Path(locator).parts==(locator,) and locator not in ('.','..') and '\\' not in locator)
            path=fixture/'source'/locator
            self.assertTrue(path.resolve()==path and path.is_file() and path.stat().st_size<=1048576)
            self.raw[source['record_id']]=path.read_bytes()
            (self.root/locator).write_bytes(self.raw[source['record_id']])
        # Bind the synthetic test decision to this actual installed catalog.
        # Source-only proposals have a different allowed-action snapshot.
        process,catalog=self.call(['catalog'])
        self.assertEqual(process.returncode,0,catalog)
        self.request['proposal']['snapshot_digest']=catalog['catalog_pages'][0]['snapshot_digest']
    def call(self,args,*,request=None,paths=None,persist=False):
        argv=[sys.executable,'-I','-S','-B',str(ROOT/'tools/workflow.py'),'--app',str(self.app),'--root',str(self.root),'--state-dir',str(self.state),'--admit-trusted-local','--decision-scope','test:scope:v1']
        for source in self.sources if paths is None else paths:argv+=['--source',source['locator']]
        if persist:argv+=['--persist-metadata']
        process=subprocess.run(argv+['--',*args],input=json.dumps(self.request if request is None else request).encode(),capture_output=True,timeout=30)
        self.assertEqual(process.stderr,b'',process.stderr.decode(errors='replace'))
        value=json.loads(process.stdout);self.assertEqual(process.returncode,value['exit_code'])
        return process,value
    def test_exact_installed_context_pages_state_and_cache(self):
        process,value=self.call(['context','plan','--input','-'],persist=True)
        self.assertEqual(process.returncode,0,value)
        self.assertEqual(value['observations']['source_acquisition'],'FILE_SAME_HANDLE_VERIFIED')
        self.assertEqual(value['observations']['storage'],'METADATA_CONFIRMED')
        self.assertGreaterEqual(tuple(map(int,value['state']['sqlite_version'].split('.'))),(3,51,3))
        self.assertGreater(value['performance']['cache']['HIT'],0)
        self.assertIsNone(value['performance']['tokens']['native_input_tokens'])
        for instruction in (r for r in value['response']['records'] if r['record_type']=='Instruction'):
            chunks=[]
            for n in range(instruction['page_count']):
                process,page=self.call(['read','page','--input','-','--instruction',instruction['record_id'],'--ordinal',str(n),'--expected-plan',instruction['plan_digest']])
                self.assertEqual(process.returncode,0,page);chunks.append(page['response']['page']['text'].encode())
            self.assertEqual(b''.join(chunks),self.raw[instruction['source_id']])
        database=(self.state/'state.sqlite3').read_bytes()
        self.assertNotIn(next(iter(self.raw.values())),database)
        self.assertEqual(value['observations']['client_delivery'],'UNKNOWN')
    def test_stale_file_and_manifest_are_nonzero_without_state(self):
        source=self.sources[0];file=self.root/source['locator'];file.write_bytes(b'changed')
        process,value=self.call(['context','plan','--input','-'],persist=True)
        self.assertNotEqual(process.returncode,0);self.assertFalse(self.state.exists())
        file.write_bytes(self.raw[source['record_id']])
        d=self.request['packet']['instructions'][0]
        process,value=self.call(['read','page','--input','-','--instruction',d['instruction_id'],'--ordinal','0','--expected-plan','sha256:'+'0'*64],persist=True)
        self.assertNotEqual(process.returncode,0);self.assertFalse(self.state.exists())
    def test_missing_source_ceiling_and_symlink_are_denied(self):
        process,value=self.call(['context','plan','--input','-'],paths=[],persist=True)
        self.assertEqual(process.returncode,3);self.assertFalse(self.state.exists())
        source=self.sources[0];path=self.root/source['locator'];path.unlink()
        outside=self.base/'outside';outside.write_bytes(self.raw[source['record_id']]);path.symlink_to(outside)
        process,value=self.call(['context','plan','--input','-'],persist=True)
        self.assertEqual(process.returncode,3);self.assertFalse(self.state.exists())
        self.assertEqual(outside.read_bytes(),self.raw[source['record_id']])
    def test_catalog_is_metadata_only_and_malformed_requests_have_typed_exit(self):
        process,value=self.call(['catalog']);self.assertEqual(process.returncode,0,value)
        self.assertEqual(value['catalog_pages'][0]['total_entries'],2)
        self.assertFalse(self.state.exists());self.assertNotIn(next(iter(self.raw.values())),json.dumps(value).encode())
        for request in ({},dict(self.request,packet={}),dict(self.request,packet=dict(self.request['packet'],task={}))):
            process,value=self.call(['context','plan','--input','-'],request=request,persist=True)
            self.assertNotEqual(process.returncode,0);self.assertFalse(self.state.exists())
    def test_malformed_model_proposal_never_grants_write(self):
        changed=copy.deepcopy(self.request);changed['proposal']['permission']='ALLOW'
        process,value=self.call(['task','prepare','--input','-','--criteria','-'],request=changed,persist=True)
        self.assertNotEqual(process.returncode,0);self.assertFalse(self.state.exists())

if __name__=='__main__':unittest.main()
