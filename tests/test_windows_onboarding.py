"""NTFS project configuration regression with a controlled native protocol fixture."""
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'),str(ROOT/'tools')]
import automatic_codex as automatic
import codex_project as bridge
import project_registry as registry
import windows_onboarding as onboarding


class NativeAdmissionTests(unittest.TestCase):
    def test_exact_server_rejects_required_or_redirected_endpoint(self):
        desired = dict(command='python.exe',args=['probe'],required=False)
        admitted = dict(enabled=True,**desired)
        self.assertTrue(onboarding.exact_server(admitted,desired))
        for changed in (dict(required=True),dict(cwd='C:/foreign'),
                        dict(env={'KEY':'fixture'}),dict(disabled_tools=['arexon_support'])):
            self.assertFalse(onboarding.exact_server({**admitted,**changed},desired))


@unittest.skipUnless(os.name=='nt','requires native NTFS')
class WindowsOnboardingTests(unittest.TestCase):
    def setUp(self):
        from arexon.policies import ProjectScope
        from arexon.state import _windows_backend

        parent = Path(os.environ.get('RUNNER_TEMP',tempfile.gettempdir())).resolve()
        self.assertGreater(shutil.disk_usage(parent).free,30*1024**3+128*1024**2)
        work = tempfile.TemporaryDirectory(dir=parent)
        self.addCleanup(work.cleanup)
        root = Path(work.name).resolve()
        backend = _windows_backend().directory(root,False)
        try:
            backend.mkdir('private')
            backend.mkdir('project')
        finally:
            backend.close()
        self.state = root/'private'
        self.root = root/'project'
        self.scope = ProjectScope(self.root)
        self.addCleanup(self.scope.close)
        self.trust = False
        self.managed = False
        self.hide_after_write = False
        self.delivery = self.state/'windows_delivery.py'
        fake_native = SimpleNamespace(
            exact_trust=automatic.exact_trust,codex_home=lambda: self.state,
            read_native_config=self.native,_stdio_rpc=self.stdio,
        )
        self.modules = fake_native, bridge, registry, None

    def native(self, executable, root, control, *, include_requirements):
        trust = 'trusted' if self.trust else 'untrusted'
        user = {'projects':{str(root):{'trust_level':trust}}}
        config = {**user}
        server = bridge._read_config(bridge._registration_bytes(root))
        if server and not self.hide_after_write:
            config['mcp_servers'] = {name:{'enabled':True,**values} for name,values in server.items()}
        return dict(config=config,layers=[dict(name=dict(type='user'),config=user)],
                    requirements={} if self.managed else None)

    @contextmanager
    def stdio(self, command, cwd, environment, *, mcp):
        self.assertTrue(mcp)
        def request(method, arguments, identifier=None):
            return {'tools':[{'name':'arexon_support'}]} if method=='tools/list' else {}
        yield request

    def execute(self, *, disable=False):
        with self.scope.activate():
            return onboarding.prepare_scoped(self.state,self.delivery,self.modules,
                                             self.state/'codex.exe',self.scope,disable)

    def test_denies_untrusted_and_managed_policy_without_writing(self):
        self.assertEqual(self.execute(),'untrusted')
        self.trust = True
        self.managed = True
        self.assertEqual(self.execute(),'unavailable')
        self.assertFalse((self.root/'.codex').exists())
        self.assertFalse((self.state/'projects.json').exists())

    def test_owns_only_one_block_and_preserves_original_settings_on_disable(self):
        self.trust = True
        original = b'model = "fixture"\n[mcp_servers.other]\ncommand="fixture"\n'
        file = onboarding.owned_config(self.root)
        try:
            file.publish(original)
        finally:
            file.close()
        self.assertEqual(self.execute(),'active')
        registered = (self.root/'.codex/config.toml').read_bytes()
        self.assertTrue(registered.startswith(original))
        self.assertEqual(self.execute(),'active')
        self.assertEqual((self.root/'.codex/config.toml').read_bytes(),registered)
        self.assertEqual(self.execute(disable=True),'disabled')
        self.assertEqual((self.root/'.codex/config.toml').read_bytes(),original)
        self.assertEqual(self.execute(),'disabled')

    def test_native_mismatch_rolls_back_first_write(self):
        self.trust = True
        self.hide_after_write = True
        with self.assertRaisesRegex(ValueError,'did not admit'):
            self.execute()
        self.assertFalse((self.root/'.codex/config.toml').exists())
        self.assertFalse((self.state/'projects.json').exists())


if __name__ == '__main__':
    unittest.main()
