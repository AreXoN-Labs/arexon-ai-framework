"""Registry fault injection through synthetic project configurations."""
import os
from pathlib import Path
import tempfile
import tomllib
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tools import codex_project as bridge, project_registry as manager


@unittest.skipUnless(os.name == 'posix', 'POSIX publication and project scope')
class RegistryCommitTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home=Path(tmp.name).resolve()
        self.project=home/'project'
        self.project.mkdir(mode=0o700)
        self.registry=manager.Registry(home/'projects.json')
        self.registry.add('sample','Synthetic queue',str(self.project),'native')
        self.adapter=SimpleNamespace(admit=lambda unused: None,__file__=str(home/'entry.py'))
        self.app=home/'release'
        self.config=self.project/'.codex/config.toml'
        self.skill=self.project.joinpath(*bridge._SKILL_DIR,'SKILL.md')
        scoped=patch.object(manager,'native_presence',side_effect=self.readback)
        scoped.start()
        self.addCleanup(scoped.stop)
        self.enable(True)
        with self.config.open('ab') as stream:
            stream.write(b'\n[mcp_servers.arexon_lite.tools.arexon_memory_read]\napproval_mode = "prompt"\n')
        self.disable()
        assert not self.skill.exists()
        self.original=self.config.read_bytes()
        self.old_registry=self.registry.path.read_bytes()

    def readback(self,*unused):
        if not self.config.exists():
            return None
        row=tomllib.loads(self.config.read_text()).get('mcp_servers',{}).get('arexon_lite')
        if row is None:
            return None
        return dict(enabled=row.get('enabled',True),transport=dict(
            type='stdio',command=row['command'],args=row['args'],cwd=row.get('cwd')))

    def enable(self,memory=None):
        return manager.configure_native(self.registry,'sample',bridge=bridge,adapter=self.adapter,
            app=self.app,executable='native-fixture',confirmed=True,memory=memory)

    def disable(self):
        return manager.change_integration(self.registry,'sample',False,bridge=bridge,adapter=self.adapter,
            app=self.app,executable='native-fixture',confirmed=True)

    def test_pre_replace_failure_restores_dormant_mcp_without_discoverable_skill(self):
        replace=os.replace
        def fail_registry(src,dest,*args,**kw):
            if dest==self.registry.path:
                raise OSError('synthetic pre-replace failure')
            return replace(src,dest,*args,**kw)
        with patch.object(manager.os,'replace',side_effect=fail_registry):
            with self.assertRaisesRegex(OSError,'pre-replace'):
                self.enable()
        self.assertEqual(self.registry.path.read_bytes(), self.old_registry)
        self.assertEqual(self.config.read_bytes(),self.original)
        self.assertFalse(self.skill.exists())

    def test_post_replace_failure_keeps_published_profile_and_its_skill(self):
        replace=os.replace
        def fail_after(src,dest,*args,**kw):
            result=replace(src,dest,*args,**kw)
            if dest==self.registry.path:
                raise OSError('synthetic post-replace failure')
            return result
        with patch.object(manager.os,'replace',side_effect=fail_after):
            with self.assertRaisesRegex(OSError,'post-replace'):
                self.enable()
        self.assertTrue(self.registry.read()[0]['activated'])
        self.assertEqual(bridge.inspect_registration(self.project)['registration'],'ENABLED')
        self.assertTrue(self.skill.is_file())

    def test_disable_commit_failure_keeps_enabled_profile_config_and_skill(self):
        self.enable()
        previous=self.config.read_bytes()
        skill=self.skill.read_bytes()
        replace=os.replace
        def fail_registry(src,dest,*args,**kw):
            if dest==self.registry.path:
                raise OSError('synthetic disable pre-replace failure')
            return replace(src,dest,*args,**kw)
        with patch.object(manager.os,'replace',side_effect=fail_registry):
            with self.assertRaisesRegex(OSError,'disable pre-replace'):
                self.disable()
        self.assertTrue(self.registry.read()[0]['activated'])
        self.assertEqual(self.config.read_bytes(),previous)
        self.assertEqual(self.skill.read_bytes(),skill)

    def test_interrupted_activation_denies_old_registry_then_recovers_exact_transport(self):
        import signal
        from arexon.policies import ProjectScope

        def kill_before_publish(unused):
            os.kill(os.getpid(),signal.SIGKILL)

        pid=os.fork()
        if pid==0:
            try:
                with patch.object(self.registry,'_publish',side_effect=kill_before_publish):
                    self.enable()
            except BaseException:
                os._exit(91)
            os._exit(92)
        _, code=os.waitpid(pid,0)
        self.assertEqual(os.waitstatus_to_exitcode(code),-signal.SIGKILL)
        self.assertEqual(self.registry.path.read_bytes(),self.old_registry)
        self.assertFalse(self.skill.exists())
        scope=ProjectScope(self.project)
        try:
            expected=bridge.owned_server_block(self.project)
            allowed=manager.native_authorizer(self.registry.path,'sample',bridge,scope,expected)
            self.assertFalse(allowed())
        finally:
            scope.close()
        result=manager.change_integration(self.registry,'sample',True,bridge=bridge,adapter=self.adapter,
            app=self.app,executable='native-fixture',confirmed=True)
        self.assertEqual(result,'ENABLED')
        self.assertIn(b'--memory',self.config.read_bytes())
        self.assertTrue(self.skill.is_file())
        self.assertIn(b'approval_mode = "prompt"',self.config.read_bytes())

    def test_atomic_registry_reader_ignores_staged_snapshot_after_kill(self):
        import signal

        directory=self.project.parent/'second'
        directory.mkdir()
        pid=os.fork()
        if pid==0:
            try:
                with patch.object(manager.os,'fsync',side_effect=lambda unused:
                                  os.kill(os.getpid(),signal.SIGKILL)):
                    self.registry.add('second','Synthetic second',directory)
            except BaseException:
                os._exit(91)
            os._exit(92)
        _, code=os.waitpid(pid,0)
        self.assertEqual(os.waitstatus_to_exitcode(code),-signal.SIGKILL)
        self.assertEqual(self.registry.path.read_bytes(),self.old_registry)
        self.assertTrue(list(self.project.parent.glob('.projects-*')))
        self.registry.add('second','Synthetic second',directory)
        self.assertEqual({row['id'] for row in self.registry.read()},{'sample','second'})

    def test_another_writer_is_rejected_without_losing_either_profile(self):
        import subprocess
        import sys

        root=self.project.parent/'second'
        root.mkdir()
        repo=Path(__file__).resolve().parents[1]
        command=[sys.executable,'-I','-S','-B','-c',
                 'import sys; sys.path.insert(0,sys.argv[1]); from tools.project_registry import Registry; '
                 'Registry(sys.argv[2]).add("second","Synthetic second",sys.argv[3])',
                 str(repo),str(self.registry.path),str(root)]
        with self.registry.edit() as rows:
            rows[0]['name']='Changed under lock'
            child=subprocess.run(command,capture_output=True,timeout=10)
            self.assertNotEqual(child.returncode,0)
            self.assertIn(b'BlockingIOError',child.stderr)
            self.assertEqual(self.registry.path.read_bytes(),self.old_registry)
        subprocess.run(command,check=True,timeout=10)
        self.assertEqual({x['id']:x['name'] for x in self.registry.read()},
                         {'sample':'Changed under lock','second':'Synthetic second'})

    def test_interrupted_config_move_restores_native_policy_before_retry(self):
        import signal
        from arexon.workflows.operations import OwnedChanges

        self.enable()
        pid=os.fork()
        if pid==0:
            try:
                def interrupt(unused_self,phase,path):
                    if phase=='AFTER_MOVE' and path=='config.toml':
                        os.kill(os.getpid(),signal.SIGKILL)
                with patch.object(OwnedChanges,'_notify',interrupt):
                    self.disable()
            except BaseException:
                os._exit(91)
            os._exit(92)
        _, code=os.waitpid(pid,0)
        self.assertEqual(os.waitstatus_to_exitcode(code),-signal.SIGKILL)
        self.assertTrue(self.registry.read()[0]['activated'])
        self.assertFalse(self.config.exists())
        self.assertEqual(self.disable(),'DISABLED')
        self.assertEqual(self.config.read_bytes(),self.original)
        self.assertFalse(self.skill.exists())

    def test_autodiscovery_does_not_readd_skill_after_a_concurrent_disable(self):
        from arexon.policies import ProjectScope
        from tools.automatic_codex import _reconcile_discovered_skill

        self.enable()
        self.disable()
        scope=ProjectScope(self.project)
        try:
            with scope.activate():
                _reconcile_discovered_skill(self.registry,bridge,scope,'sample')
        finally:
            scope.close()
        self.assertFalse(self.skill.exists())

    def test_successful_rolled_back_first_enable_does_not_block_repetition(self):
        target=self.project.parent/'legacy'
        target.mkdir()
        self.registry.add('legacy','Synthetic legacy',target,'native')
        desired=bridge._server_block(target,self.app,Path(self.adapter.__file__).absolute(),False)
        def legacy():
            return manager.change_integration(self.registry,'legacy',True,bridge=bridge,adapter=self.adapter,
                app=self.app,executable='native-fixture',confirmed=True)
        with (patch.object(bridge,'project_root',return_value=target),
              patch.object(manager,'native_presence',side_effect=[None,{'enabled':True,'transport':None}])):
            with self.assertRaisesRegex(ValueError,'did not admit'):
                legacy()
        expected=tomllib.loads(desired.decode())['mcp_servers']['arexon_lite']
        response=dict(enabled=True,transport=dict(type='stdio',**expected))
        with (patch.object(bridge,'project_root',return_value=target),
              patch.object(manager,'native_presence',side_effect=[None,response])):
            self.assertEqual(legacy(),'ENABLED')
        self.assertTrue(target.joinpath(*bridge._SKILL_DIR,'SKILL.md').exists())

    def test_enable_recovers_parked_scope_before_selecting_transport(self):
        import signal
        from arexon.workflows.operations import OwnedChanges

        pid=os.fork()
        if pid==0:
            try:
                def interrupt(unused_self,phase,path):
                    if phase=='AFTER_MOVE' and path=='config.toml':
                        os.kill(os.getpid(),signal.SIGKILL)
                with patch.object(OwnedChanges,'_notify',interrupt):
                    self.enable()
            except BaseException:
                os._exit(91)
            os._exit(92)
        _, code=os.waitpid(pid,0)
        self.assertEqual(os.waitstatus_to_exitcode(code),-signal.SIGKILL)
        self.assertFalse(self.config.exists())
        self.assertEqual(manager.change_integration(self.registry,'sample',True,bridge=bridge,
                 adapter=self.adapter,app=self.app,executable='native-fixture',confirmed=True),'ENABLED')
        self.assertIn(b'--memory',self.config.read_bytes())
        self.assertIn(b'approval_mode = "prompt"',self.config.read_bytes())
        self.assertTrue(self.registry.read()[0]['activated'])

    def test_missing_owned_config_cannot_certify_upstream_is_disabled(self):
        self.enable()
        self.config.unlink()  # Deliberate user change in this synthetic fixture.
        before=self.registry.path.read_bytes()
        with patch.object(manager,'native_presence',return_value={'enabled':True}):
            with self.assertRaisesRegex(ValueError,'upstream'):
                self.disable()
        self.assertEqual(self.registry.path.read_bytes(),before)
        self.assertFalse(self.config.exists())
