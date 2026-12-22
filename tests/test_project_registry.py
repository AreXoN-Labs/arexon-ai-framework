import hashlib
"""Registry consent, project isolation, and native-dashboard regressions."""

from contextlib import redirect_stderr
import importlib.util
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import tomllib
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

    def test_unavailable_directory_can_be_restored_or_explicitly_forgotten(self):
        memory = self.root / 'facts.txt'
        memory.write_text('Source-cited information\n')
        row = self.store.add('p', 'Example', self.root)
        moved = self.root.with_name('shelved')
        self.root.rename(moved)
        self.assertEqual(self.registry.directory_status(row), 'UNAVAILABLE')
        self.root.symlink_to(moved, target_is_directory=True)
        self.assertEqual(self.registry.directory_status(row), 'IDENTITY_ERROR')
        with self.assertRaises(ValueError):
            self.registry.forget_unavailable(self.store, 'p', expected_path=self.root, confirmed=True)
        self.root.unlink()
        moved.rename(self.root)
        self.assertEqual(self.registry.directory_status(row), 'AVAILABLE')
        self.assertEqual(self.store.read(), [row])
        self.root.rename(moved)
        with self.assertRaisesRegex(ValueError, 'confirmation'):
            self.registry.forget_unavailable(self.store, 'p', expected_path=self.root, confirmed=False)
        with self.assertRaisesRegex(ValueError, 'expected'):
            self.registry.forget_unavailable(self.store, 'p', expected_path=moved, confirmed=True)
        result = self.registry.forget_unavailable(self.store, 'p', expected_path=self.root, confirmed=True)
        self.assertEqual(result['project_data'], 'PRESERVED')
        self.assertEqual(self.store.read(), [])
        self.assertEqual((moved / memory.name).read_text(), 'Source-cited information\n')

    def test_discovery_suggests_only_an_identity_bound_rename(self):
        if self.registry.notice_identity(self.root.stat()) is None:
            self.skipTest('Host does not expose a durable directory birth time')
        self.store.add('p','Example',self.root,mode='native')
        with self.store.edit() as entries:
            entries[0]['activated'] = True
        self.bridge.configure('enable', self.root, app=self.app, launcher=self.daily,
                              binding=(self.registry.notice_identity(self.root.stat()), self.root,
                                       self.store.path, 'p'))
        state = self.store.path.read_bytes()
        copied = self.root.with_name('copy')
        shutil.copytree(self.root, copied)
        self.assertIsNone(self.registry.rebind_candidate(self.store,self.bridge,copied,self.app,self.daily))
        moved = self.root.with_name('moved')
        self.root.rename(moved)
        self.assertIsNone(self.registry.rebind_candidate(self.store,self.bridge,copied,self.app,self.daily))
        self.assertEqual(self.registry.rebind_candidate(self.store,self.bridge,moved,self.app,self.daily)['id'], 'p')
        event = dict(hook_event_name='SessionStart', source='startup', cwd=str(moved))
        cache = self.store.path.with_name('native-discovery-notices')
        notice = self.registry.startup_notice(self.store,self.bridge,StringIO(json.dumps(event)),cache,
                                              launcher=self.daily,app=self.app)
        self.assertIn('Previous profile found', notice['systemMessage'])
        self.assertFalse(self.registry.startup_notice(self.store,self.bridge,StringIO(json.dumps(event)),cache,
                                                    launcher=self.daily,app=self.app))
        self.assertEqual(self.store.path.read_bytes(), state)

    def test_native_rebind_preserves_previous_configuration_on_postflight_failure(self):
        project_id = self.registry.notice_identity(self.root.stat())
        if project_id is None:
            self.skipTest('Host does not expose a durable directory birth time')
        self.store.add('p', 'Example', self.root, mode='native')
        with self.store.edit() as entries:
            entries[0]['activated'] = True
        before_registry = self.store.path.read_bytes()
        controls = self.root / '.codex'
        controls.mkdir()
        (controls/'config.toml').write_text('# unrelated setting\nmodel = "sample"\n')
        binding = (project_id, self.root, self.store.path, 'p')
        self.bridge.configure('enable', self.root, app=self.app, launcher=self.daily, binding=binding)
        settings = tomllib.loads(self.bridge.owned_server_block(self.root).decode())['mcp_servers'][self.bridge.NAME]
        old_native = dict(enabled=True, transport=dict(type='stdio', **settings))
        moved = self.root.with_name('moved')
        self.root.rename(moved)
        config = moved/'.codex/config.toml'
        before_config = config.read_bytes()

        def rebind():
            return self.registry.configure_native(self.store,'p',bridge=self.bridge,adapter=self.adapter,
                          app=self.app,executable='codex',confirmed=True,destination=moved)

        with patch.object(self.registry,'native_presence',return_value=None):
            with self.assertRaisesRegex(ValueError, 'Confirm trust'):
                rebind()
        self.assertEqual(config.read_bytes(), before_config)
        with patch.object(self.registry,'native_presence',side_effect=[old_native,None]):
            with self.assertRaisesRegex(ValueError, 'expected scoped'):
                rebind()
        self.assertEqual(config.read_bytes(), before_config)
        self.assertEqual(self.store.path.read_bytes(), before_registry)
        self.assertEqual(self.registry.rebind_candidate(self.store,self.bridge,moved,self.app,self.daily)['id'], 'p')

    def test_public_registry_requires_owner_consent_and_pins_launch(self):
        self.store.add('p','Project',self.root)
        def change(confirmed, enabled=True):
            return self.registry.change_integration(self.store,'p',enabled,bridge=self.bridge,
                adapter=self.adapter,app=self.app,executable='codex',confirmed=confirmed)
        with self.assertRaisesRegex(ValueError,'confirmation'):
            change(False)
        settings=dict(command=str(Path(sys.executable).absolute()),
            args=['-I','-S','-B',str(self.daily),'--app',str(self.app),'--project-root',str(self.root),'mcp-lite','--registry-control',str(self.store.path),'--registry-id','p'],
            cwd=str(self.root),type='stdio')
        with patch.object(self.registry,'native_presence',side_effect=[None,{'enabled':True,'transport':settings},None,None]):
            self.assertEqual(change(True),'ENABLED')
            entry=self.store.get(self.store.read(),'p')
            command=self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily,registry=self.store)
            self.assertIn('required=false',command[-1])
            self.assertIn('--registry-control',command[-1])
            self.assertIn('-c',self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily,plain=True))
        warning=StringIO()
        with patch.object(self.registry,'native_presence',side_effect=[{'enabled':True},{'enabled':True},{'enabled':False}]), redirect_stderr(warning):
            self.assertEqual(['codex','--cd',str(self.root)],
                self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily))
            thread='00000000-0000-0000-0000-000000000001'
            plain=self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily,plain=True,resume=thread)
            self.assertEqual(plain[:3],['codex','resume',thread])
            self.assertIn('mcp_servers.arexon_lite={enabled=false,command="/usr/bin/false"}',plain)
        self.assertIn('optional profile unavailable',warning.getvalue())
        live=self.registry.session_authorizer(self.store.path,'p',self.bridge,self.root,self.app,self.daily)
        self.assertTrue(live('tools/call','arexon_support','client'))
        (self.app/'.arexon-receipt.json').unlink()
        warning=StringIO()
        with redirect_stderr(warning):
            self.assertNotIn('-c',self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily))
        self.assertIn('Starting Codex',warning.getvalue())
        self.assertEqual(change(True,False),'DISABLED')
        self.assertIsNone(self.store.get(self.store.read(),'p')['pin'])
        self.assertFalse(live('tools/call','arexon_support','client'))

    def test_confirmed_enrollment_creates_scoped_profile_without_project_configuration(self):
        target = self.root / 'new'
        def enroll(confirmed=True):
            return self.registry.enroll_session(self.store,'new','New project',target,
                bridge=self.bridge,adapter=self.adapter,app=self.app,executable='codex',confirmed=confirmed,create=True)
        with self.assertRaisesRegex(ValueError, 'confirmation'):
            enroll(False)
        self.assertFalse(target.exists())

        def presence(executable, root, override):
            if override is None:
                return None
            expected = self.registry._session_settings(self.bridge, root, self.app, self.daily, (self.store.path, 'new'))
            return dict(enabled=True,transport=dict(type='stdio', **expected))

        with patch.object(self.registry,'native_presence',side_effect=presence):
            entry = enroll()
        self.assertEqual(self.store.read(),[entry])
        self.assertTrue(entry['enabled'])
        self.assertEqual(list(target.iterdir()),[])
        self.assertTrue(self.registry.session_authorizer(self.store.path,'new',self.bridge,target,self.app,self.daily)())
        with self.assertRaises(ValueError):
            enroll()
        self.assertEqual(self.store.read(),[entry])

    def test_discovery_only_suggests_nearest_external_git_root(self):
        self.store.add('main','Existing project',self.root)
        nested = self.root/'clone'
        (nested/'.git').mkdir(parents=True)
        task = nested/'subdir'
        task.mkdir()
        original = self.store.path.read_bytes()
        self.assertEqual(self.registry.discover_project(self.store,self.bridge,task),
                         dict(status='UNREGISTERED',root=str(nested),profile_id=None))
        self.assertEqual(self.registry.discover_project(self.store,self.bridge,self.root)['status'],'REGISTERED')
        self.assertEqual(self.store.path.read_bytes(),original)

    def test_failed_enrollment_leaves_no_profile_or_mcp_changes(self):
        native = self.root/'.codex'
        native.mkdir()
        config = native/'config.toml'
        config.write_bytes(b'# existing\n')
        self.store.add('other','Other',native)
        original = self.store.path.read_bytes()
        with patch.object(self.registry,'native_presence',return_value={'enabled':True}):
            with self.assertRaisesRegex(ValueError, 'conflict'):
                self.registry.enroll_session(self.store,'project','External',self.root,
                    bridge=self.bridge,adapter=self.adapter,app=self.app,executable='codex',confirmed=True)
        self.assertEqual(self.store.path.read_bytes(),original)
        self.assertEqual(config.read_bytes(),b'# existing\n')

    def test_create_does_not_follow_a_replaced_parent(self):
        target = self.root/'new'
        other = self.root.with_name('other')
        other.mkdir()
        original_open = os.open

        def replace_before_open(path,*args,**kwargs):
            if path == self.root:
                self.root.rename(self.root.with_name('retained'))
                self.root.symlink_to(other,target_is_directory=True)
            return original_open(path,*args,**kwargs)

        with patch.object(self.registry.os,'open',side_effect=replace_before_open):
            with self.assertRaises((OSError,ValueError)):
                self.registry.enroll_session(self.store,'new','New',target,bridge=self.bridge,
                    adapter=self.adapter,app=self.app,executable='codex',confirmed=True,create=True)
        self.assertFalse((other/'new').exists())
        self.assertEqual(self.store.read(),[])

    def test_scoped_registry_launch_uses_a_verified_managed_client_when_path_is_empty(self):
        self.store.add('p','Project',self.root)
        home = self.store.path.parent
        app = home/'versions'/'qualified'/'app'
        expected = str(home/'clients'/'0.179.0'/'bin'/'codex')
        local_client = SimpleNamespace(installed_client=lambda candidate:
                                       expected if candidate == home/'clients' else None)
        adapter = SimpleNamespace(REPO=ROOT, __file__=str(self.daily),
                                  load=lambda name,path: local_client if path.stem=='macos_codex' else self.bridge)
        with (patch.object(self.registry.sys,'platform','darwin'),
              patch.object(self.registry.shutil,'which',return_value=None),
              patch.object(self.registry,'launch_command',return_value=[expected]) as compose,
              patch.object(self.registry.subprocess,'call',return_value=0) as execute):
            self.assertEqual(self.registry.main(['--registry',str(self.store.path),'--app',
                                                str(app),'launch','p'],adapter),0)
        self.assertEqual(compose.call_args.args[0],expected)
        execute.assert_called_once_with([expected],cwd=str(self.root))

    def test_explicit_clean_resume_uses_the_process_local_override_without_a_probe(self):
        entry=self.store.add('p','Project',self.root)
        thread='00000000-0000-0000-0000-000000000001'
        with patch.object(self.registry,'native_presence',side_effect=ValueError('unknown')) as probe:
            args = self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily,plain=True,resume=thread)
            probe.assert_not_called()
        self.assertEqual(args[:3],['codex','resume',thread])
        self.assertEqual(tomllib.loads(args[-1])['mcp_servers']['arexon_lite'],
                         {'enabled':False,'command':'/usr/bin/false'})
        with self.assertRaisesRegex(ValueError,'with --plain'):
            self.registry.launch_command('codex',entry,self.bridge,self.app,self.daily,resume=thread)

    def test_unavailable_registry_revokes_only_optional_callback(self):
        gate=self.registry.session_authorizer(self.store.path,'p',self.bridge,self.root,self.app,self.daily)
        self.store.path.write_text('{')
        self.store.path.chmod(0o600)
        self.assertFalse(gate('tools/call','arexon_support','client'))

    def test_native_malformed_result_rolls_back_only_expected_block(self):
        self.store.add('p','Project',self.root,'native')
        desired=self.bridge._server_block(self.root,self.app,self.daily,False)
        with (patch.object(self.bridge,'project_root',return_value=self.root),
              patch.object(self.registry,'native_presence',side_effect=[None,{'enabled':True,'transport':None}])):
            with self.assertRaisesRegex(ValueError,'did not admit'):
                self.registry.change_integration(self.store,'p',True,bridge=self.bridge,adapter=self.adapter,
                    app=self.app,executable='codex',confirmed=True)
        self.assertFalse(self.store.get(self.store.read(),'p')['activated'])
        self.assertFalse((self.root/'.codex/config.toml').exists())
        self.assertFalse((self.root/'.agents/skills/arexon-specialist-and-memory/SKILL.md').exists())
        history=self.root/'.codex/.arexon-operations'
        operation,=(path.name for path in history.iterdir() if path.is_dir())
        evidence=self.bridge.registration_evidence(self.root,operation)
        self.assertEqual(evidence['recorded_status'],'ROLLED_BACK')
        after=self.bridge._plan(None,'enable',desired)[1]
        self.assertEqual(evidence['files'][0]['after'],'sha256:'+hashlib.sha256(after).hexdigest())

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
