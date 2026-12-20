"""Registry consent, project isolation, and native-dashboard regressions."""

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]


def tool(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/'tools'/f'{name}.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base=Path(self.temp.name).resolve()
        self.root=base/'project'
        self.root.mkdir()
        self.app=base/'app'
        self.app.mkdir()
        for name in ('.arexon-admission.json','.arexon-receipt.json'):
            (self.app/name).write_text('{}')
        self.registry=tool('project_registry')
        self.bridge=tool('codex_project')
        self.store=self.registry.Registry(base/'projects.json')
        self.daily=ROOT/'tools/daily.py'
        self.adapter=SimpleNamespace(admit=lambda app:app,__file__=str(self.daily))

    def test_longest_canonical_root_and_duplicate_rejection(self):
        child=self.root/'nested'
        child.mkdir()
        self.store.add('main','Main',self.root)
        self.store.add('nested','Nested',child)
        self.assertEqual(self.store.detect(child)['id'],'nested')
        with self.assertRaises(ValueError):
            self.store.add('different','Duplicate root',self.root)
        self.assertEqual(len(self.store.read()),2)

    def test_public_registry_requires_owner_consent_and_pins_launch(self):
        self.store.add('p','Project',self.root)
        def change(confirmed, enabled=True):
            return self.registry.change_integration(self.store,'p',enabled,bridge=self.bridge,
                adapter=self.adapter,app=self.app,executable='codex',confirmed=confirmed)
        with self.assertRaisesRegex(ValueError,'confirmation'):
            change(False)
        settings=dict(command=str(Path(sys.executable).absolute()),
            args=['-I','-S','-B',str(self.daily),'--app',str(self.app),'--project-root',str(self.root),'mcp-lite'],
            cwd=str(self.root),type='stdio')
        with patch.object(self.registry,'native_presence',side_effect=[None,{'enabled':True,'transport':settings},None,None]):
            self.assertEqual(change(True),'ENABLED')
            entry=self.store.get(self.store.read(),'p')
            self.assertIn('-c',self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily))
            self.assertNotIn('-c',self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily,plain=True))
        with patch.object(self.registry,'native_presence',return_value={'enabled':True}):
            with self.assertRaisesRegex(ValueError,'defines'):
                self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily)
            plain=self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily,plain=True)
            self.assertIn('mcp_servers.arexon_lite.enabled=false',plain)
        (self.app/'.arexon-receipt.json').write_text('{"updated":true}')
        with self.assertRaisesRegex(ValueError,'confirm activation'):
            self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily)
        self.assertEqual(change(True,False),'DISABLED')
        self.assertIsNone(self.store.get(self.store.read(),'p')['pin'])

    def test_native_malformed_result_rolls_back_only_expected_block(self):
        self.store.add('p','Project',self.root,'native')
        desired=self.bridge._server_block(self.root,self.app,self.daily,False)
        with (patch.object(self.bridge,'project_root',return_value=self.root),
              patch.object(self.bridge,'inspect_registration',return_value={'registration':'DISABLED'}),
              patch.object(self.bridge,'configure',side_effect=[{'registration':'ENABLED'},{'registration':'DISABLED'}]) as configure,
              patch.object(self.registry,'native_presence',side_effect=[None,{'enabled':True,'transport':None}])):
            with self.assertRaisesRegex(ValueError,'did not admit'):
                self.registry.change_integration(self.store,'p',True,bridge=self.bridge,adapter=self.adapter,
                    app=self.app,executable='codex',confirmed=True)
        self.assertEqual(configure.call_args.kwargs['expected'],desired)
        self.assertFalse(self.store.get(self.store.read(),'p')['activated'])

    def test_guardian_events_are_auxiliary_even_without_parent_identity(self):
        observer,report=tool('session_monitor'),tool('monitor_report')
        cases=[('user',5),('guardian_review',9)]
        paths=[]
        for i,(kind,amount) in enumerate(cases):
            key=f'00000000-0000-0000-0000-00000000000{i}'
            path=self.root/f'rollout-2026-12-20T08-00-00-{key}.jsonl'
            def event(kind,payload):
                return json.dumps(dict(type=kind,payload=payload,timestamp='2026-12-20T08:00:00Z'))+'\n'
            path.write_text(event('session_meta',dict(id=key,cwd=str(self.root),parent_thread_id=None,thread_source=kind,source='cli'))
                + event('event_msg',dict(type='token_count',info=dict(total_token_usage=dict(input_tokens=amount,cached_input_tokens=0,
                    output_tokens=0,reasoning_output_tokens=0,total_tokens=amount))))
                + event('event_msg',dict(type='task_complete',turn_id='t',duration_ms=80)))
            paths.append(path)
        captured=report.inspect_logs(paths,log_root=self.root,observer=observer)
        self.assertEqual(captured['projects'][0]['metrics']['total_tokens']['value'],5)
        auxiliary=captured['sessions'][1]
        self.assertEqual((auxiliary['kind'],auxiliary['role'],auxiliary['total_tokens']),('codex-auto-review','child',9))
        self.assertIn('2026-12-20',auxiliary['last_activity'])
