"""Actual source FILE/context composition; installed/native checks stay separate."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from arexon.cli.services import ProjectServices
from arexon.extensions.catalog import task_digest

ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('services_daily',ROOT/'tools/daily.py');daily=importlib.util.module_from_spec(s);s.loader.exec_module(daily)


class Context:
    def check_cancelled(self):pass


class ProjectServicesTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve()/'project';self.root.mkdir()
        self.services=ProjectServices(ROOT/'src',self.root,daily);self.ctx=Context()

    def choice(self,**changes):
        return dict(task='Implement Python code',catalog_digest=self.services.library.digest,skills=['specialist-python'],agents=[],reason='The task needs existing Python and test guidance.',confidence='HIGH',**changes)

    def test_native_choice_single_preparation_preserves_mandatory_and_dependencies(self):
        job=self.services.prepare(self.choice(),self.ctx);frames=[];offset=0
        while True:
            page=self.services.context(dict(job_id=job['job_id'],context_digest=job['context_digest'],offset=offset,count=3),self.ctx);frames.extend(page['frames'])
            if page['next_offset'] is None:break
            offset=page['next_offset']
        self.assertEqual(len(frames),job['frames'])
        originals=b''.join(f['text'].encode() for f in frames)
        self.assertIn(b'Python implementation',originals)
        self.assertIn(b'Behavioral test design',originals)
        self.assertIn(b'rule-permission-not-inferred',originals)
        self.assertIsNone(job['actual_model_tokens']);self.assertEqual(job['agents_launched'],0)
        released=self.services.context(dict(job_id=job['job_id'],context_digest=job['context_digest'],operation='release'),self.ctx);self.assertEqual(released['status'],'RELEASED_RAM_ONLY')
        with self.assertRaises(ValueError):self.services.context(dict(job_id=job['job_id'],context_digest=job['context_digest']),self.ctx)

    def test_invalid_or_stale_native_choice_cannot_initialize_project(self):
        args=self.choice();args['catalog_digest']='sha256:'+'0'*64
        with self.assertRaises(ValueError):self.services.prepare(args,self.ctx)
        self.assertEqual(list(self.root.iterdir()),[])

    def test_page_revalidates_current_source_and_never_uses_changed_instruction(self):
        job=self.services.prepare(self.choice(),self.ctx)
        (self.root/'guidance/specialists/specialist-python.md').write_bytes(b'Owner edit must be preserved.')
        with self.assertRaises(ValueError):self.services.context(dict(job_id=job['job_id'],context_digest=job['context_digest']),self.ctx)
        self.assertEqual((self.root/'guidance/specialists/specialist-python.md').read_bytes(),b'Owner edit must be preserved.')

    def test_explicit_cited_memory_survives_fresh_service_and_invalidates_changed_source(self):
        (self.root/'note.md').write_text('The current build uses existing source pins.')
        self.services.memory(dict(operation='remember',entry_id='build-note',text='Build uses source pins.',sources=['note.md']),self.ctx)
        other=ProjectServices(ROOT/'src',self.root,daily)
        result=other.memory(dict(operation='search',query='build',sources=['note.md']),self.ctx)
        self.assertEqual(len(result['entries']),1)
        (self.root/'note.md').write_text('Changed meaning; old fact must expire.')
        result=other.memory(dict(operation='search',query='build',sources=['note.md']),self.ctx)
        self.assertEqual(result['entries'],[])

    def test_linked_state_and_incomplete_memory_requests_cannot_write(self):
        with self.assertRaises(ValueError):self.services.memory(dict(operation='remember',sources=['note.md']),self.ctx)
        self.assertEqual(list(self.root.iterdir()),[])
        outside=self.root.parent/'outside';outside.mkdir();(self.root/'.arexon-session').symlink_to(outside,target_is_directory=True)
        with self.assertRaises(OSError):self.services.prepare(self.choice(),self.ctx)
        self.assertEqual(list(outside.iterdir()),[])

    def test_protocol_discovery_advertises_host_workflow_and_only_registered_tools(self):
        server=self.services.server()
        value=server.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='owned-test',version='1'))))
        self.assertIn('model already handling',value['result']['instructions'])
        server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        listed=server.accept(dict(jsonrpc='2.0',id=2,method='tools/list',params={}))
        self.assertEqual({row['name'] for row in listed['result']['tools']},{'arexon_catalog','arexon_prepare','arexon_context','arexon_memory'})
        server.close()


    def test_simple_task_needs_no_optional_skill_or_actor(self):
        args=self.choice();args['skills']=[]
        job=self.services.prepare(args,self.ctx)
        page=self.services.context(dict(job_id=job['job_id'],context_digest=job['context_digest'],count=3),self.ctx)
        self.assertEqual(job['agents_launched'],0)
        self.assertGreater(job['frames'],0)
        self.assertEqual(page['task'],args['task'])

    def test_release_stale_job_does_not_read_or_retain_its_source(self):
        job=self.services.prepare(self.choice(),self.ctx)
        (self.root/'guidance/specialists/specialist-python.md').unlink()
        result=self.services.context(dict(job_id=job['job_id'],context_digest=job['context_digest'],operation='release'),self.ctx)
        self.assertEqual(result['status'],'RELEASED_RAM_ONLY')

    def test_forget_missing_source_fact_after_fresh_host_open(self):
        (self.root/'note.md').write_text('Own fact source.')
        self.services.memory(dict(operation='remember',entry_id='own',text='Own fact.',sources=['note.md']),self.ctx)
        (self.root/'note.md').unlink()
        other=ProjectServices(ROOT/'src',self.root,daily)
        other.memory(dict(operation='forget',entry_id='own',sources=['note.md']),self.ctx)
        result=other.memory(dict(operation='search',query='own',sources=['note.md']),self.ctx)
        self.assertEqual(result['entries'],[])

    def test_linked_source_root_ancestor_cannot_create_memory_state(self):
        outside=self.root.parent/'outside';outside.mkdir();actual=outside/'project';actual.mkdir();(actual/'note.md').write_text('Own fixture.')
        link=self.root.parent/'link';link.symlink_to(outside,target_is_directory=True)
        other=ProjectServices(ROOT/'src',link/'project',daily)
        with self.assertRaises((ValueError,OSError)):other.memory(dict(operation='remember',entry_id='own',text='Own fact.',sources=['note.md']),self.ctx)
        self.assertFalse((actual/'.arexon-session').exists())

    def test_advertised_context_tool_allows_late_frames_with_handler_bounds(self):
        # Host-owned boundary fixture, not a C08 preparation/manifest qualification.
        directory=self.root/'context-fixture';directory.mkdir();body=b'Own source.';(self.root/'note.md').write_bytes(body)
        frames=[dict(text='fixture-frame-'+str(i)) for i in range(150)]
        raw=json.dumps(dict(task='Pagination boundary fixture',frames=frames)).encode();(directory/'context.json').write_bytes(raw);pin='sha256:'+hashlib.sha256(raw).hexdigest()
        self.services._jobs['fixture']=dict(digest=pin,path=directory,sources=[dict(locator='note.md',byte_length=len(body),digest='sha256:'+hashlib.sha256(body).hexdigest())])
        server=self.services.server();server.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='owned-test',version='1'))));server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        response=server.accept(dict(jsonrpc='2.0',id=2,method='tools/call',params=dict(name='arexon_context',arguments=dict(job_id='fixture',context_digest=pin,offset=129,count=3))))
        self.assertNotIn('error',response);self.assertFalse(response['result']['isError'])
        value=json.loads(response['result']['content'][0]['text']);self.assertEqual(value['frames'][0]['text'],'fixture-frame-129');self.assertEqual(value['next_offset'],132)
        server.close()

    def test_uncertain_model_choice_cannot_be_promoted_to_high_by_adapter(self):
        args=self.choice();args['confidence']='LOW'
        with self.assertRaises(ValueError):self.services.prepare(args,self.ctx)
        self.assertEqual(list(self.root.iterdir()),[])

if __name__=='__main__':unittest.main()
