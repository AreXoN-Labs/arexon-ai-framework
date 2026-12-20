"""Direct-file qualification of an explicit C09-admitted combined candidate.

Run with retained Python -I -S -B and AREXON_BASELINE_APP. Do not discover this
file into source-only suites. Actual local CLI/FILE/SQLite operations use owned
temporary fixtures; host callbacks and catalog selections are explicit fixtures,
not AI selection, model/AppServer conformance, messaging or skill-effectiveness
evidence. Source and state namespaces are separate; no repository copy is made.
"""
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest


ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('merged_installed_daily',ROOT/'tools/daily.py')
daily=importlib.util.module_from_spec(spec);spec.loader.exec_module(daily)


class MergedInstalledTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        value=os.environ.get('AREXON_BASELINE_APP')
        if not value:raise RuntimeError('Run direct with an explicit AREXON_BASELINE_APP candidate')
        cls.app=daily.admit(Path(value)).resolve()

    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='arexon-merged-',dir='/private/tmp')
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name).resolve();self.base.chmod(0o700)
        self.root=self.base/'source';self.root.mkdir(mode=0o700)
        self.owned=self.base/'owned-state';self.owned.mkdir(mode=0o700)
        guidance=self.root/'guidance';guidance.mkdir(mode=0o700)
        self.original=b'Preserve this synthetic project and verify changed behavior.\n'
        (guidance/'quality.md').write_bytes(self.original)
        self.catalog=dict(format_version='1.0',license_expression='MIT',entries=[dict(
            id='fixture-quality',kind='SKILL',path='guidance/quality.md',
            description='Required synthetic project acceptance guidance',requires=[],mandatory=True)])
        (guidance/'catalog.json').write_text(json.dumps(self.catalog))
        self.project=daily._catalog_project(self.root)
        for directory in (self.base,self.root,self.owned):
            self.assertEqual(stat.S_IMODE(directory.stat().st_mode),0o700)

    def call(self,args,*,project=None,success=True):
        result=subprocess.run([sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),
            '--app',str(self.app),'--project-root',str(project or self.root),*map(str,args)],
            capture_output=True,timeout=60)
        if success:self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        return result

    def result(self,args,**kwargs):return json.loads(self.call(args,**kwargs).stdout)

    def test_installed_module_origins_and_live_scoped_approval(self):
        names=('arexon.policies.admission','arexon.workflows.operations','arexon.cli.host',
               'arexon.workflows.automation','arexon.cli.recovery','arexon.library')
        for name in names:
            module=importlib.import_module(name)
            self.assertTrue(Path(module.__file__).resolve().is_relative_to(self.app),name)
        from arexon.policies.admission import TrustedAdmissionHost,scoped_intent,intent_key
        from arexon.contracts.validation import ContractError,identity
        value=scoped_intent(project_id=self.project['project_id'],actor_id='operator',task_id='task',
            action='state.write',resource_id='fixture-state',payload_digest=identity('owned-fixture'),
            config_digest=identity('fixture-config'),policy_digest=identity('fixture-policy'))
        issuer=object()
        host=TrustedAdmissionHost(project_id=self.project['project_id'],actor_id='operator',
            config_digest=value['config_digest'],policy_digest=value['policy_digest'],
            issuer=issuer,host_ceiling=[intent_key(value)])
        ticket=host.approve(value,issuer=issuer,human_identity='fixture-operator',assurance='DECLARED')
        receipt=host.check_approval(ticket,value)
        self.assertEqual(receipt['grants_created'],0)
        self.assertEqual(receipt['authentication'],'NOT_PERFORMED_BY_FRAMEWORK')
        with self.assertRaises(ContractError):host.check_approval(json.loads(json.dumps(receipt)),value)
        host.revoke(ticket,issuer=issuer)
        with self.assertRaises(ContractError):host.check_approval(ticket,value)

    def test_installed_registered_callback_and_pending_scheduler_observation(self):
        from arexon.cli.host import RegisteredHost,HostBridge
        from arexon.contracts.validation import identity
        from arexon.workflows.automation import EventHooks,HookResult,Scheduler
        observed=[]
        model_rows=[dict(slug='fixture/model',visibility='list',
            supported_reasoning_levels=[dict(effort='fixture-effort',description='Fixture only')],
            input_modalities=['text'],supported_in_api=True)]
        request=dict(request_id='request',project_id=self.project['project_id'],task_id='task',
            context_digest=identity('fixture-context'),provider='fixture',model='fixture/model',
            reasoning='fixture-effort',prompt='Execute the registered local fixture callback.',
            required_capabilities=['input:text'],session_id=None)
        def callback(value,cancellation):
            observed.append(value['request_id'])
            reply={key:value[key] for key in ('request_id','project_id','task_id','context_digest','model')}
            reply.update(session_id='fixture-session',chunks=[dict(sequence=0,
                data=b'{"text":"actual installed callback"}')],usage=None)
            return reply
        bridge=HostBridge(self.project['project_id'],{'fixture':RegisteredHost(callback,model_rows)})
        schema=dict(type='object',properties={'text':{'type':'string'}},required=['text'],additionalProperties=False)
        reply=bridge.invoke(request,reply_schema=schema)
        self.assertEqual(reply['value']['text'],'actual installed callback')
        self.assertEqual(observed,['request']);self.assertIsNone(reply['native_usage'])
        self.assertEqual(reply['invocation_scope'],'REGISTERED_CALLBACK_ONLY_NOT_AUTOMATIC_NATIVE_QUALIFICATION')
        effects=[];scope=identity('fixture-automation');access=dict(project_id=self.project['project_id'],current_scope=scope)
        hooks=EventHooks(self.project['project_id'],scope)
        hooks.register_hook('guard','before.schedule',lambda c,p:HookResult('PENDING'),
            critical=True,enabled=True,**access)
        hooks.register_action('work',lambda c,p:effects.append(p['job_id']) or HookResult('PASS'),**access)
        scheduler=Scheduler(self.project['project_id'],scope,hooks)
        scheduler.add('job','fixture-owner','work',0,**access)
        scheduler.tick(0,**access);self.assertEqual(effects,[])
        scheduler.enable('job',True,**access)
        job=scheduler.tick(0,**access)['jobs'][0]
        self.assertEqual(job['state'],'PENDING');self.assertEqual(effects,[])
        hooks.resolve(job['operation_id'],'guard',HookResult('PASS',identity('fixture-host-observation')),**access)
        result=scheduler.observe('job',**access)
        self.assertEqual(result['jobs'][0]['state'],'DONE')
        scheduler.tick(1,**access);scheduler.observe('job',**access)
        self.assertEqual(effects,['job']);self.assertFalse(result['durable'])

    def test_installed_owned_file_changes_apply_and_rollback_preserve_user_file(self):
        from arexon.workflows.operations import OwnedChanges,Change
        (self.root/'owned.txt').write_bytes(b'original owned bytes\n')
        keep=self.root/'keep.txt';keep.write_bytes(b'unrelated user fixture\n')
        with OwnedChanges(str(self.root),'installed-fixture') as manager:
            plan=manager.plan('fixture-operation',[Change('owned.txt',b'original owned bytes\n',b'changed owned bytes\n')])
            applied=manager.apply(plan)
            self.assertEqual(applied['status'],'APPLIED')
            self.assertEqual((self.root/'owned.txt').read_bytes(),b'changed owned bytes\n')
            self.assertEqual(keep.read_bytes(),b'unrelated user fixture\n')
            rolled_back=manager.rollback(plan)
            self.assertEqual(rolled_back['status'],'ROLLED_BACK')
        self.assertEqual((self.root/'owned.txt').read_bytes(),b'original owned bytes\n')
        self.assertEqual(keep.read_bytes(),b'unrelated user fixture\n')

    def test_actual_state_cli_checkpoint_verify_and_unregistered_restore(self):
        from arexon.cli.recovery import ProjectRecovery
        state=self.owned/'state';snapshot=self.owned/'snapshot';restored=self.owned/'restored'
        initial=self.result(['state','init','--state-dir',state])
        self.assertEqual(initial['project_id'],self.project['project_id'])
        self.assertEqual(initial['records'],1);self.assertEqual(initial['foreign_keys'],1)
        manifest=self.result(['state','checkpoint','--state-dir',state,'--destination',snapshot])
        self.assertEqual(manifest['project_id'],self.project['project_id']);self.assertEqual(manifest['objects'],[])
        verified=self.result(['state','verify','--state-dir',state,'--snapshot',snapshot])
        self.assertTrue(verified['verified']);self.assertEqual(verified['scope'],'OWNED_METADATA_ONLY')
        result=self.result(['state','restore','--state-dir',state,'--snapshot',snapshot,'--destination',restored])
        self.assertEqual(result['activation'],'UNREGISTERED');self.assertFalse(result['grants_restored'])
        self.assertEqual(result['external_effects'],'NOT_RECONCILED')
        self.assertNotEqual(result['project']['origin_instance_id'],self.project['origin_instance_id'])
        inspected=ProjectRecovery(self.root,restored,result['project']).inspect()
        self.assertEqual(inspected['records'],1);self.assertEqual(inspected['historical_eligibility'],'UNVERIFIED')
        self.assertEqual(stat.S_IMODE(restored.stat().st_mode),0o700)

    def test_foreign_project_and_exact_instance_pins_cannot_open_existing_state(self):
        from arexon.cli.recovery import ProjectRecovery
        state=self.owned/'state';snapshot=self.owned/'snapshot'
        self.result(['state','init','--state-dir',state])
        self.result(['state','checkpoint','--state-dir',state,'--destination',snapshot])
        database=state/'state.sqlite3';before=hashlib.sha256(database.read_bytes()).digest()
        foreign=self.base/'foreign-source';foreign.mkdir(mode=0o700)
        result=self.call(['state','inspect','--state-dir',state],project=foreign,success=False)
        self.assertNotEqual(result.returncode,0)
        altered=dict(self.project,origin_instance_id='instance-'+'f'*32)
        with self.assertRaises(ValueError):ProjectRecovery(self.root,state,altered).inspect()
        result=self.call(['state','verify','--state-dir',state,'--snapshot',snapshot],project=foreign,success=False)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(hashlib.sha256(database.read_bytes()).digest(),before)
        self.assertEqual(self.result(['state','inspect','--state-dir',state])['records'],1)

    def test_actual_library_import_discovery_and_original_transitive_instruction_frames(self):
        from arexon.extensions.catalog import task_digest
        listing=self.result(['library','list'])
        packed=(self.app/'arexon/library/catalog-v2.json').is_file()
        if packed:
            self.assertEqual(len(listing['entries']),50)
            self.assertEqual(listing['total'],840)
            self.assertEqual(listing['next_offset'],50)
        else:
            self.assertEqual(len(listing['entries']),32)
        self.assertEqual(listing['quality'],'CONTENT_CANDIDATE_NOT_PARITY_QUALIFICATION')
        selected='specialist-model-integration'
        closure={selected,'specialist-security-review','specialist-test-design'}
        user_file=self.root/'user.txt';user_file.write_bytes(b'preserve this user-owned fixture\n')
        first=self.result(['library','import','--skill',selected])
        self.assertEqual(first['status'],'APPLIED');self.assertEqual(first['selected'],3)
        self.assertEqual(first['agents_launched'],0);self.assertIsNone(first['actual_token_usage'])
        imported={path.name for path in (self.root/'guidance/specialists').iterdir()}
        self.assertEqual(imported,{key+'.md' for key in closure})
        self.assertFalse((self.root/'guidance/specialists/specialist-technical-writing.md').exists())
        unchanged=self.result(['library','import','--skill',selected])
        self.assertEqual(unchanged['status'],'UNCHANGED');self.assertEqual(unchanged['changed_files'],0)
        discovery=self.result(['discover']);entries={row['id']:row for row in discovery['entries']}
        self.assertEqual(set(entries),closure|{'fixture-quality'})
        self.assertTrue(entries['fixture-quality']['mandatory'])
        self.assertTrue(all(not entries[key]['mandatory'] for key in closure))
        task='Implement a synthetic model adapter with explicit failure behavior.'
        decision=dict(catalog_digest=discovery['catalog_digest'],task_digest=task_digest(task),
            skills=[selected],agents=[],confidence='HIGH',reason='EXPLICIT TEST FIXTURE; NOT AI SELECTION')
        selection=self.base/'selection.json';selection.write_text(json.dumps(decision))
        output=self.base/'handoff'
        manifest=self.result(['prepare',task,'--selection',selection,'--output',output,'--guidance-license','MIT'])
        context=json.loads((output/'context.json').read_bytes())
        request=json.loads((output/'request.json').read_bytes())
        sources={row['record_id']:row for row in request['packet']['catalog']['sources']}
        project_paths={'guidance/quality.md'}|{'guidance/specialists/'+key+'.md' for key in closure}
        source_paths={row['locator'] for row in sources.values()}
        self.assertTrue(project_paths<=source_paths)
        if (self.app/'arexon/library/rule-policy.json').is_file():
            rule_paths=source_paths-project_paths
            self.assertTrue(rule_paths)
            self.assertTrue(all(path.startswith('guidance/rules/') for path in rule_paths))
            self.assertIn('rule-permission-not-inferred',context['rules']['mandatory_ids'])
        else:
            self.assertEqual(project_paths,source_paths)
        library=daily.specialist_library(self.app)
        received={key:bytearray() for key in sources}
        ordinals={key:[] for key in sources}
        for frame in context['frames']:
            received[frame['source_id']].extend(frame['text'].encode('utf-8'))
            ordinals[frame['source_id']].append(frame['ordinal'])
        for key,row in sources.items():
            expected=(self.root/row['locator']).read_bytes()
            self.assertEqual(bytes(received[key]),expected)
            self.assertEqual(ordinals[key],list(range(len(ordinals[key]))))
            self.assertEqual(row['digest'],'sha256:'+hashlib.sha256(expected).hexdigest())
            if row['locator']!='guidance/quality.md':
                entry=Path(row['locator']).stem
                self.assertEqual(expected,library.materialize([entry])['bodies'][row['locator']])
        self.assertEqual(context['selected_agent_ids'],[])
        self.assertEqual(manifest['instruction_bytes'],sum(len(value) for value in received.values()))
        self.assertEqual(user_file.read_bytes(),b'preserve this user-owned fixture\n')
        self.assertEqual((self.root/'guidance/quality.md').read_bytes(),self.original)
        edited=self.root/'guidance/specialists'/f'{selected}.md'
        edited.write_bytes(edited.read_bytes()+b'\nUser-owned local edit.\n')
        preserved=edited.read_bytes()
        conflict=self.call(['library','import','--skill',selected],success=False)
        self.assertNotEqual(conflict.returncode,0);self.assertEqual(edited.read_bytes(),preserved)


if __name__=='__main__':unittest.main()
