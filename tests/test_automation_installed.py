"""Direct C09-installed MCP/FILE/memory integration; no native Codex claim.

Run this versioned suite explicitly with retained Python -I -S -B and
AREXON_BASELINE_APP. No source fallback, SDK, model, network or global setup.
"""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class AutomationInstalledTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (sys.flags.isolated and sys.flags.no_site) or sys.flags.optimize:
            raise RuntimeError('Actual C09 retained -I -S -B required')
        cls.app=Path(os.environ['AREXON_BASELINE_APP']).resolve()
        spec=importlib.util.spec_from_file_location('automation_installed_daily',ROOT/'tools/daily.py')
        cls.daily=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.daily)
        cls.daily.admit(cls.app)
        from arexon.cli.mcp import MCPStdioClient
        cls.client_type=MCPStdioClient

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='arexon-automation-',dir='/private/tmp')
        self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve()/'project';self.root.mkdir(mode=0o700)
        self.original=b'Explicit synthetic source; preserve exactly.\n';(self.root/'note.md').write_bytes(self.original)

    def connect(self):
        process=subprocess.Popen([sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'--app',str(self.app),'--project-root',str(self.root),'mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        client=self.client_type(process.stdout,process.stdin,allowed_tools=['arexon_catalog','arexon_prepare','arexon_context','arexon_memory'],timeout_seconds=30)
        self.addCleanup(self.close,client,process);client.initialize();return client

    def close(self,client,process):
        client.close()
        if not process.stdin.closed:process.stdin.close()
        code=process.wait(timeout=5);error=process.stderr.read();process.stdout.close();process.stderr.close()
        self.assertEqual(code,0,error);self.assertEqual(error,b'')

    def call(self,client,name,args):
        response=client.call_tool(name,args);self.assertFalse(response.get('isError'),response)
        return response['structuredContent']

    def test_isolated_claude_pilot_offers_only_read_only_support(self):
        argv=[sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'--app',str(self.app),
              '--project-root',str(self.root),'mcp-lite','--claude-pilot']
        process=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        client=self.client_type(process.stdout,process.stdin,allowed_tools=['arexon_support'],timeout_seconds=30)
        self.addCleanup(self.close,client,process)
        client.initialize()
        self.assertEqual([row['name'] for row in client.list_tools()['tools']],['arexon_support'])
        response=client.call_tool('arexon_support',{'task':'Correct a typo in the API reference.','sources':['note.md']})
        self.assertNotIn('io.github.arexon-labs/performance-v1',response['_meta'])
        self.assertFalse(response['isError'])
        self.assertIn('Work in Claude Code',response['content'][0]['text'])
        denied=client.call_tool('arexon_support',{'task':'Correct a typo.','sources':['../outside.md']})
        self.assertTrue(denied['isError'])
        refused=subprocess.run(argv+['--memory'],input=b'',capture_output=True,timeout=30)
        self.assertNotEqual(refused.returncode,0)
        self.assertEqual(refused.stdout,b'')
        self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},{'note.md':self.original})

    def test_codex_lite_stdio_delivers_compact_light_and_keeps_scope(self):
        argv=[sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'--app',str(self.app),
              '--project-root',str(self.root),'mcp-lite']
        process=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        client=self.client_type(process.stdout,process.stdin,allowed_tools=['arexon_support'],timeout_seconds=30)
        self.addCleanup(self.close,client,process)
        instructions=client.initialize()['instructions']
        self.assertIn('Use arexon_support for required project guidance or targeted specialist help.',instructions[:250])
        self.assertIn('Handle routine work natively when no extra guidance is needed.',instructions[:250])
        self.assertNotIn('arexon_memory',instructions)
        task='Correct the function so it returns the first matching item for a duplicate key.'
        result=client.call_tool('arexon_support',{'task':task,'sources':['lookup.py']})
        self.assertFalse(result['isError'])
        body=result['content'][0]['text']
        self.assertTrue(body.startswith('AreXoN Lite LIGHT'))
        metrics=result['_meta']['io.github.arexon-labs/performance-v1']
        self.assertIn(metrics['mode'],{'LIGHT','SMART','DEEP'})
        self.assertEqual(set(metrics['handler']),{'secs','nanos'})
        self.assertEqual(set(metrics['context_preparation']),{'secs','nanos'})
        self.assertTrue(all(isinstance(key,str) for key in metrics['selected_resources']))
        self.assertNotIn('note.md',str(metrics))
        self.assertGreater(metrics['selected_resource_count'],0)
        self.assertIn('[rule-permission-not-inferred]',body)
        self.assertIn('## Acceptance',body)
        self.assertNotIn('## Provenance',body)
        self.assertTrue(body.endswith('End of AreXoN guidance.'))
        denied=client.call_tool('arexon_support',{'task':task,'sources':['../outside.py']})
        self.assertTrue(denied['isError'])
        self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},{'note.md':self.original})

    def test_codex_lite_requests_registered_required_guidance_for_implementation(self):
        self.daily.init_guidance(self.app,self.root)
        argv=[sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'--app',str(self.app),
              '--project-root',str(self.root),'mcp-lite']
        process=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        client=self.client_type(process.stdout,process.stdin,allowed_tools=['arexon_support'],timeout_seconds=30)
        self.addCleanup(self.close,client,process)
        instructions=client.initialize()['instructions']
        self.assertIn('Obtain registered guidance with arexon_support for implementation or review with known paths.',instructions[:250])
        self.assertIn('Surface unavailable required guidance before affected work.',instructions)

    def test_codex_lite_memory_and_required_guidance_fit_deferred_namespace_preview(self):
        self.daily.init_guidance(self.app, self.root)
        argv = [sys.executable, '-I', '-S', '-B', str(ROOT/'tools/daily.py'), '--app', str(self.app),
                '--project-root', str(self.root), 'mcp-lite', '--memory']
        process = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        client = self.client_type(process.stdout, process.stdin, allowed_tools=['arexon_support','arexon_memory','arexon_memory_read'], timeout_seconds=30)
        self.addCleanup(self.close, client, process)
        instructions = client.initialize()['instructions']
        preview = instructions.splitlines()[0][:250]
        self.assertIn('arexon_memory_read can retrieve current cited decisions.', preview)
        self.assertIn('Obtain registered guidance with arexon_support for implementation or review with known paths.', preview)
        self.assertIn('Handle routine work natively', preview)
        tools = {row['name']:row for row in client.list_tools()['tools']}
        self.assertEqual(set(tools), {'arexon_support','arexon_memory','arexon_memory_read'})
        reader=tools['arexon_memory_read']
        self.assertEqual(reader['annotations'],{'openWorldHint':False,'readOnlyHint':True})
        self.assertEqual(set(reader['inputSchema']['properties']['operation']['enum']),
                         {'search_relevant','recall_many'})
        self.assertNotIn('fact_sources',reader['inputSchema']['properties'])
        self.assertNotIn('annotations',tools['arexon_memory'])
        self.assertIn('source freshness', tools['arexon_memory']['description'])
        self.assertIn('fact_sources', tools['arexon_memory']['description'])
        self.assertIn('fact_sources', tools['arexon_memory']['inputSchema']['properties'])

    def test_codex_lite_memory_can_save_independent_citations_within_one_scope(self):
        peer = self.root/'peer.md'
        peer.write_text('The current formatter decision.')
        argv = [sys.executable, '-I', '-S', '-B', str(ROOT/'tools/daily.py'), '--app', str(self.app),
                '--project-root', str(self.root), 'mcp-lite', '--memory']

        def connect():
            process = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            client = self.client_type(process.stdout, process.stdin, allowed_tools=['arexon_memory'], timeout_seconds=30)
            self.addCleanup(self.close, client, process)
            client.initialize()
            return client, process

        client, process = connect()
        paths = ['note.md', 'peer.md']
        first = self.call(client, 'arexon_memory', dict(operation='remember', entry_id='prior',
                          text='Formatter prior decision.', sources=paths, fact_sources=['note.md']))
        self.assertEqual(first['status'], 'SAVED')
        denied = client.call_tool('arexon_memory', dict(operation='remember', entry_id='outside',
                                  text='No permission.', sources=['note.md'], fact_sources=['peer.md']))
        self.assertTrue(denied['isError'])
        denied = client.call_tool('arexon_memory', dict(operation='recall', entry_id='prior',
                                  sources=paths, fact_sources=['note.md']))
        self.assertTrue(denied['isError'])
        current = self.call(client, 'arexon_memory', dict(operation='remember', entry_id='current',
                            text='Formatter current decision.', sources=paths, fact_sources=[str(peer)]))
        self.assertEqual(current['status'], 'SAVED')
        client.close()
        if not process.stdin.closed:
            process.stdin.close()
        self.assertEqual(process.wait(timeout=5), 0)
        (self.root/'note.md').write_text('Prior decision superseded.')
        again, _ = connect()
        read = self.call(again, 'arexon_memory', dict(operation='recall_many',
                         entry_ids=['prior','current'], sources=paths))
        self.assertEqual({row['entry_id']:row['status'] for row in read['results']},
                         {'prior':'STALE','current':'CURRENT'})
        self.assertEqual(set(read['cited_sources'].values()), {'peer.md'})
        self.assertEqual([row['entry_id'] for row in read['entries']], ['current'])

    def test_exact_installed_modules_and_840_inert_resources(self):
        import importlib
        for name in ('arexon.cli.mcp','arexon.cli.services','arexon.context.workspace_memory','arexon.performance.experiment'):
            self.assertTrue(Path(importlib.import_module(name).__file__).resolve().is_relative_to(self.app))
        library=self.daily.specialist_library(self.app)
        rights=self.daily.library_rights(self.app,library)
        self.assertEqual(rights['status'],'VERIFIED_LOCAL_LICENSE_INVENTORY')
        self.assertEqual(rights['entries'],840)
        self.assertEqual(rights['version'],json.loads((self.app/'.arexon-receipt.json').read_text())['application_version'])
        self.assertEqual(library.statistics()['available_by_kind'],dict(SKILL=360,AGENT=90,COMMAND=120,RULE=150,PROCEDURE=40,TEMPLATE=40,WORKFLOW=40))

    def test_actual_stdio_task_context_and_release(self):
        client=self.connect();names={row['name'] for row in client.list_tools()['tools']}
        self.assertEqual(names,{'arexon_catalog','arexon_prepare','arexon_context','arexon_memory'})
        library=self.daily.specialist_library(self.app)
        job=self.call(client,'arexon_prepare',dict(task='Implement Python code',catalog_digest=library.digest,skills=['specialist-python'],agents=[],reason='EXPLICIT INTEGRATION FIXTURE; NOT AI CHOICE',confidence='HIGH'))
        self.assertEqual(job['agents_launched'],0);self.assertIsNone(job['actual_model_tokens'])
        frames=[];offset=0
        while True:
            page=self.call(client,'arexon_context',dict(job_id=job['job_id'],context_digest=job['context_digest'],offset=offset,count=3));frames.extend(page['frames'])
            if page['next_offset'] is None:break
            offset=page['next_offset']
        text=''.join(row['text'] for row in frames)
        self.assertEqual(len(frames),job['frames'])
        for required in ('Python implementation','Behavioral test design','rule-permission-not-inferred'):
            self.assertIn(required,text)
        self.assertEqual(self.call(client,'arexon_context',dict(job_id=job['job_id'],context_digest=job['context_digest'],operation='release'))['status'],'RELEASED_RAM_ONLY')
        self.assertEqual((self.root/'note.md').read_bytes(),self.original)

    def test_actual_memory_cold_restart_change_and_forget(self):
        client=self.connect()
        self.call(client,'arexon_memory',dict(operation='remember',entry_id='source-fact',text='The synthetic source preserves exact bytes.',sources=['note.md']))
        again=self.connect();found=self.call(again,'arexon_memory',dict(operation='search',query='synthetic',sources=['note.md']))
        self.assertIn('source-fact',json.dumps(found))
        exact=self.call(again,'arexon_memory',dict(operation='recall',entry_id='source-fact',sources=['note.md']))
        self.assertEqual([x['entry_id'] for x in exact['entries']],['source-fact'])
        self.assertEqual(set(exact['cited_sources'].values()),{'note.md'})
        (self.root/'note.md').write_bytes(b'Changed owned source.')
        stale=self.call(again,'arexon_memory',dict(operation='recall',entry_id='source-fact',sources=['note.md']))
        self.assertEqual((stale['entries'],stale['invalidated_entry_ids']),([],['source-fact']))
        invalidated=self.call(again,'arexon_memory',dict(operation='search',query='synthetic',sources=['note.md']))
        self.assertEqual(invalidated['entries'],[])
        self.assertEqual(invalidated['invalidated_entry_ids'],['source-fact'])
        self.call(again,'arexon_memory',dict(operation='forget',entry_id='source-fact',sources=['note.md']))
        self.assertNotIn('source-fact',json.dumps(self.call(again,'arexon_memory',dict(operation='search',query='synthetic',sources=['note.md']))))

    def test_relevant_memory_search_qualifies_matching_sources_after_restart(self):
        peer=self.root/'peer.md'
        peer.write_text('The independent policy.')
        sources=['note.md','peer.md']
        private=self.root/'.arexon-session'
        private.mkdir(mode=0o700)
        state=private/'memory';state.mkdir(mode=0o700)
        from arexon.cli.local import ACTOR,CONFIG,POLICY
        from arexon.context.workspace_memory import WorkspaceMemory
        from arexon.contracts.validation import identity
        project=self.daily._catalog_project(self.root)
        memory=WorkspaceMemory(project,self.root,state,owner=ACTOR,source_paths=sources,
            permission_scope=identity(dict(project=project['project_id'],purpose='explicit-workspace-facts-v1',
                                           policy=POLICY,owner=ACTOR)),
            actor=ACTOR,policy_digest=POLICY,config_digest=CONFIG)
        memory.remember('unrelated','An archive record',paths=['note.md'])
        memory.remember('independent','Deployment policy is local',paths=['peer.md'])
        memory.save()
        client=self.connect()
        (self.root/'note.md').write_bytes(b'Changed unrelated owned source.')
        found=self.call(client,'arexon_memory',dict(operation='search_relevant',query='deployment',sources=sources))
        self.assertEqual([row['entry_id'] for row in found['entries']], ['independent'])
        self.assertEqual(found['source_scope'], 'MATCHED_CITATIONS_CHECKED')
        self.assertEqual(found['invalidated_entry_ids'], [])
        self.assertEqual(set(found['cited_sources'].values()), {'peer.md'})
        peer.write_text('Changed independent policy')
        stale=self.call(client,'arexon_memory',dict(operation='search_relevant',query='deployment',sources=sources))
        self.assertEqual(stale['entries'], [])
        self.assertEqual(stale['invalidated_entry_ids'], ['independent'])

    def test_batch_memory_returns_shared_source_provenance_and_per_fact_status(self):
        client=self.connect()
        peer=self.root/'peer.md'
        peer.write_text('The independent policy.')
        sources=['note.md','peer.md']
        self.call(client,'arexon_memory',dict(operation='remember',entry_id='source-fact',
                  text='The synthetic source preserves exact bytes.',sources=['note.md']))
        self.call(client,'arexon_memory',dict(operation='remember',entry_id='peer-fact',
                  text='The independent source remains current.',sources=sources))
        before=self.call(client,'arexon_memory',dict(operation='recall_many',
                         entry_ids=['peer-fact','source-fact','unknown'],sources=sources))
        self.assertEqual([x['status'] for x in before['results']],['CURRENT','CURRENT','NOT_FOUND'])
        self.assertEqual(set(before['cited_sources'].values()),{'note.md','peer.md'})
        (self.root/'note.md').write_bytes(b'Changed owned source.')
        after=self.call(client,'arexon_memory',dict(operation='recall_many',
                        entry_ids=['peer-fact','source-fact','unknown'],sources=sources))
        self.assertEqual([x['status'] for x in after['results']],['STALE','STALE','NOT_FOUND'])
        issue,=after['source_issues'].values()
        self.assertEqual(issue,{'path':'note.md','status':'CHANGED'})
        self.assertEqual(after['entries'],[])

    def test_oversized_memory_batch_returns_a_bounded_remedy(self):
        client=self.connect()
        ids=['first','second','third']
        for key in ids:
            self.call(client,'arexon_memory',dict(operation='remember',entry_id=key,
                       text='x'*45000,sources=['note.md']))
        rejected=self.call(client,'arexon_memory',dict(operation='recall_many',entry_ids=ids,sources=['note.md']))
        self.assertEqual(rejected['status'],'RESPONSE_TOO_LARGE')
        self.assertEqual(rejected['entries'],[])
        exact=self.call(client,'arexon_memory',dict(operation='recall_many',entry_ids=ids[:1],sources=['note.md']))
        self.assertEqual(len(exact['entries'][0]['text']),45000)

    def test_operator_transitions_for_task_created_by_installed_launcher(self):
        if not (self.app/'arexon/cli/task_state.py').is_file():
            self.skipTest('Task ledger is available in the alpha-local recipe')
        parent = self.root.parent/'state'; parent.mkdir(mode=0o700)
        output = self.root.parent/'job'
        launcher = [sys.executable, '-I', '-S', '-B', str(ROOT/'tools/daily.py'),
                    '--app', str(self.app), '--project-root', str(self.root)]

        def run(*args):
            process = subprocess.run(launcher + list(args), capture_output=True, timeout=30)
            self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
            return json.loads(process.stdout)

        job = run('prepare', 'Read the original note', '--instruction', 'note.md',
                  '--guidance-license', 'MIT', '--output', str(output), '--state-parent', str(parent))
        state, = parent.iterdir()
        task = ['task-state', '--state-dir', str(state), '--task', job['task_id']]
        self.assertEqual(run(*task)['state'], 'PLANNED')
        self.assertEqual(run(*task, '--to', 'STARTED', '--expected-revision', '1')['revision'], 2)
        self.assertEqual(run(*task)['state'], 'STARTED')
        denied = subprocess.run(launcher + task + ['--to', 'CLAIMED', '--expected-revision', '1'],
                                capture_output=True, timeout=30)
        self.assertNotEqual(denied.returncode, 0)
        self.assertEqual(run(*task)['state'], 'STARTED')

    def test_invalid_choice_cannot_initialize_project(self):
        client=self.connect()
        before=sorted(p.name for p in self.root.iterdir())
        for confidence,pin in [('LOW',self.daily.specialist_library(self.app).digest),('HIGH','sha256:'+'0'*64)]:
            response=client.call_tool('arexon_prepare',dict(task='Implement Python code',catalog_digest=pin,skills=['specialist-python'],agents=[],reason='Invalid explicit integration fixture.',confidence=confidence))
            self.assertTrue(response['isError'])
            self.assertEqual(sorted(p.name for p in self.root.iterdir()),before)


if __name__=='__main__':unittest.main(verbosity=2)
