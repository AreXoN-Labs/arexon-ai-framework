"""Model-free scope and startup regressions against the existing project APIs."""
import importlib.util
import io
import json
import os
from pathlib import Path
import shlex
import sys
import tempfile
import tomllib
from types import SimpleNamespace
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))

from arexon.contracts.validation import ContractError, identity
from arexon.policies import TrustedOperation
from arexon.policies import ProjectScope, durable_identity, scoped_directory
from arexon.workflows.operations import Change, OwnedChanges


def load(name):
    spec = importlib.util.spec_from_file_location(name, REPO / 'tools' / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@unittest.skipUnless(os.name == 'posix', 'held directory tests require the POSIX adapter')
class NativeProjectScopeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / 'original'
        self.root.mkdir()
        (self.root / 'details').mkdir()
        (self.root / 'details' / 'source').write_bytes(b'original')
        self.scope = ProjectScope(self.root)
        self.addCleanup(self.scope.close)

    def replace_directory(self):
        original = self.root.with_name('retired')
        self.root.rename(original)
        (self.root / 'details').mkdir(parents=True)
        (self.root / 'details' / 'source').write_bytes(b'replacement')
        return original

    def test_scoped_open_cannot_switch_after_path_admission(self):
        with self.scope.activate():
            # Change the directory after validating its canonical location.
            def after_admission():
                self.replace_directory()
            with patch.object(self.scope, 'check', side_effect=after_admission):
                directory = scoped_directory(self.root / 'details')
                try:
                    fd = os.open('source', os.O_RDONLY, dir_fd=directory)
                    try:
                        self.assertEqual(os.read(fd, 100), b'original')
                    finally:
                        os.close(fd)
                finally:
                    os.close(directory)
            with self.assertRaises((ContractError, OSError)):
                scoped_directory(self.root)
            # Restore before the callback's final check.
            self.root.rename(self.base / 'other')
            (self.base / 'retired').rename(self.root)

    def test_no_project_data_operation_can_open_the_replacement(self):
        adapter = load('daily')
        project = adapter._catalog_project(self.root)
        digest = identity('test')
        kwargs = dict(project=project, root=self.root, actor='owner', policy_digest=digest,
                      config_digest=digest, deadline_ms=1000)
        with self.assertRaises(ContractError), self.scope.activate():
            self.replace_directory()
            with self.assertRaises(ContractError):
                TrustedOperation(**kwargs)
            with self.assertRaises(ContractError):
                OwnedChanges(str(self.root / 'details'), 'native-scope-test')
        self.assertEqual((self.root / 'details' / 'source').read_bytes(), b'replacement')
        self.assertEqual(set((self.root / 'details').iterdir()), {self.root / 'details' / 'source'})

    def test_owned_changes_already_open_does_not_target_replacement(self):
        with self.assertRaises(ContractError), self.scope.activate():
            with OwnedChanges(str(self.root / 'details'), 'native-scope-test') as manager:
                plan = manager.plan('native-test', [Change('source', b'original', b'updated')])
                original = self.replace_directory()
                with self.assertRaises(ValueError):
                    manager.apply(plan)
        self.assertEqual((original / 'details' / 'source').read_bytes(), b'original')
        self.assertEqual((self.root / 'details' / 'source').read_bytes(), b'replacement')

    def test_uncertified_registry_row_cannot_authorize_an_existing_owned_block(self):
        registry = load('project_registry')
        bridge = load('codex_project')
        owner = registry.Registry(self.base / 'projects.json')
        owner.add('original', 'Original', self.root, mode='native')
        allowed = registry.native_authorizer(owner.path, 'original', bridge, self.scope, b'owned')
        with patch.object(bridge, 'inspect_registration', return_value={'registration':'ENABLED'}) as check:
            self.assertFalse(allowed())
            check.assert_not_called()
            with owner.edit() as rows:
                rows[0]['activated'] = True
            self.assertTrue(allowed())
            check.assert_called_once()

    def test_disabled_native_block_recovery_preserves_unrelated_changes(self):
        bridge = load('codex_project')
        app = self.base / 'app'
        adapter = self.base / 'daily.py'
        original = (5, 6, 7), self.base / 'earlier', self.base / 'registry.json', 'test'
        expected = bridge._server_block(self.root, app, adapter, True, binding=original)
        controls = self.root / '.codex'
        controls.mkdir()
        config = controls / 'config.toml'
        config.write_bytes(b'# unrelated original settings\n')
        bridge.configure('enable', self.root, app=app, launcher=adapter, memory=True, binding=original)
        bridge.configure('disable', self.root, expected=expected, memory=True)
        changed = b'# unrelated settings edited after disable\n'
        config.write_bytes(changed)
        self.assertEqual(bridge.prior_disabled_blocks(self.root), [expected])
        self.assertEqual(config.read_bytes(), changed)

    def test_closed_scope_cannot_reuse_a_descriptor(self):
        other = ProjectScope(self.root)
        other.close()
        with self.assertRaises(ContractError):
            other.duplicate()

    def test_startup_is_advisory_once_per_new_project(self):
        registry = load('project_registry')
        bridge = load('codex_project')
        owner = registry.Registry(self.base / 'projects.json')
        owner.add('original', 'Original', self.root, mode='native')
        newcomer = self.base / 'new project'
        newcomer.mkdir()
        cache = self.base / 'native-discovery-notices'
        before = owner.path.read_bytes()

        def run(path, source='startup'):
            body = json.dumps(dict(hook_event_name='SessionStart', source=source, cwd=str(path))).encode()
            return registry.startup_notice(owner, bridge, io.BytesIO(body), cache)

        with patch.object(registry, 'require_space'):
            self.assertIn('Existing profile', run(self.root / 'details')['systemMessage'])
            self.assertEqual(run(self.root / 'details'), {})
            self.assertEqual(run(newcomer, 'resume'), {})
            message = run(newcomer)['systemMessage']
            self.assertIn('New project', message)
            self.assertIn('To skip', message)
            self.assertNotIn('\n!', message)
            self.assertEqual(run(newcomer), {})
        self.assertEqual(len(cache.read_bytes().splitlines()), 2)
        self.assertEqual(before, owner.path.read_bytes())
        self.assertEqual(list(newcomer.iterdir()), [])

    def test_existing_unregistered_folder_gets_one_quoted_owner_command(self):
        registry = load('project_registry')
        bridge = load('codex_project')
        owner = registry.Registry(self.base / 'projects.json')
        root = self.base / "existing 'notes' $some-folder"
        root.mkdir()
        (root / 'notes.txt').touch()
        launcher = self.base / 'daily.py'
        app = self.base / 'qualified app'
        app.mkdir()
        cache = self.base / 'native-discovery-notices'
        body = json.dumps(dict(hook_event_name='SessionStart', source='startup', cwd=str(root))).encode()
        with patch.object(registry, 'notice_identity', return_value=(1, 2, 3)), patch.object(registry, 'require_space'):
            message = registry.startup_notice(owner, bridge, io.BytesIO(body), cache,
                                              launcher=launcher, app=app)['systemMessage']
            self.assertEqual(registry.startup_notice(owner, bridge, io.BytesIO(body), cache,
                                                    launcher=launcher, app=app), {})
        self.assertIn('Existing project (unregistered)', message)
        command, = (line[1:] for line in message.splitlines() if line.startswith('!'))
        header, policy = (line for line in message.splitlines() if line.startswith(('[projects.', 'trust_level')))
        self.assertEqual(tomllib.loads(header + '\n' + policy),
                         {'projects': {str(root): {'trust_level': 'trusted'}}})
        self.assertLess(message.index(header), message.index('!'+command))
        self.assertIn('/mcp verbose', message)
        args = shlex.split(command)
        self.assertEqual(args[-7:], ['inline-enroll', str(root), '--identity', '1', '2', '3', '--confirm'])
        self.assertEqual(args[args.index('--app') + 1], str(app))
        self.assertNotIn('--memory', args)
        self.assertEqual(owner.read(), [])
        self.assertEqual({p.name for p in root.iterdir()}, {'notes.txt'})

    def test_inline_enrollment_requires_consent_identity_and_effective_registration(self):
        try:
            identity = durable_identity(self.root.stat())
        except ValueError:
            self.skipTest('Host does not expose a durable directory birth time')
        registry = load('project_registry')
        bridge = load('codex_project')
        owner = registry.Registry(self.base / 'projects.json')
        adapter = SimpleNamespace(admit=lambda app: None, __file__=str(self.base / 'daily.py'))
        config = self.root / '.codex/config.toml'
        config.parent.mkdir()
        original = b'# unrelated configuration\n'
        config.write_bytes(original)
        options = dict(bridge=bridge, adapter=adapter, app=self.base / 'app', executable='codex')
        with patch.object(Path, 'cwd', return_value=self.root), patch.object(registry, 'require_space'):
            with self.assertRaisesRegex(ValueError, 'Explicit owner confirmation'):
                registry.inline_enroll(owner, self.root, identity, confirmed=False, **options)
            with self.assertRaisesRegex(ValueError, 'identity changed'):
                registry.inline_enroll(owner, self.root, (0, 0, 0), confirmed=True, **options)
            with patch.object(registry, 'native_presence', return_value=None):
                with self.assertRaisesRegex(ValueError, 'Codex did not admit') as failed:
                    registry.inline_enroll(owner, self.root, identity, confirmed=True, **options)
                self.assertIn('[projects.' + json.dumps(str(self.root)) + ']', str(failed.exception))
                self.assertIn('Rerun the same enrollment command', str(failed.exception))
            self.assertEqual(owner.read(), [])
            self.assertEqual(config.read_bytes(), original)

            def observed(executable, root, override):
                if bridge.inspect_registration(root)['registration'] == 'DISABLED':
                    return None
                settings = tomllib.loads(bridge.owned_server_block(root).decode())['mcp_servers'][bridge.NAME]
                return dict(enabled=True, transport=dict(type='stdio', command=settings['command'], args=settings['args']))

            with patch.object(registry, 'native_presence', side_effect=observed):
                self.assertEqual(registry.inline_enroll(owner, self.root, identity, confirmed=True, **options)['integration'], 'ENABLED')
                with self.assertRaisesRegex(ValueError, 'no longer matches an unregistered project'):
                    registry.inline_enroll(owner, self.root, identity, confirmed=True, **options)
        row, = owner.read()
        self.assertTrue(row['activated'])
        self.assertTrue(config.read_bytes().startswith(original))
        self.assertNotIn(b'--memory', config.read_bytes())

    def test_inline_retry_adopts_only_its_exact_journaled_registration(self):
        try:
            identity = durable_identity(self.root.stat())
        except ValueError:
            self.skipTest('Host does not expose a durable directory birth time')
        registry = load('project_registry')
        bridge = load('codex_project')
        owner = registry.Registry(self.base / 'projects.json')
        adapter = SimpleNamespace(admit=lambda app: None, __file__=str(self.base / 'daily.py'))
        import hashlib
        key = 'project-' + hashlib.sha256(os.fsencode(self.root)).hexdigest()[:16]
        binding = (identity, self.root, owner.path, key)
        app = self.base / 'app'
        launcher = Path(adapter.__file__)
        exact = bridge._server_block(self.root, app, launcher, False, binding=binding)
        operation = 'inline-' + hashlib.sha256(exact).hexdigest()[:20] + '-fixture'
        options = dict(bridge=bridge, adapter=adapter, app=app, executable='codex', confirmed=True)
        bridge.configure('enable', self.root, app=app, launcher=launcher, binding=binding, operation_id='other-enable')
        settings = tomllib.loads(exact.decode())['mcp_servers'][bridge.NAME]
        native = dict(enabled=True,transport=dict(type='stdio', command=settings['command'], args=settings['args']))
        with patch.object(Path, 'cwd', return_value=self.root), patch.object(registry, 'require_space'), \
                patch.object(registry, 'native_presence', return_value=native):
            with self.assertRaisesRegex(ValueError, 'Preserve the existing'):
                registry.inline_enroll(owner, self.root, identity, **options)
            self.assertEqual(owner.read(), [])
            bridge.configure('disable', self.root, expected=exact)
            bridge.configure('enable', self.root, app=app, launcher=launcher, binding=binding, operation_id=operation)
            config = self.root / '.codex/config.toml'
            externally_restored = config.read_bytes()
            bridge.configure('disable', self.root, expected=exact)
            config.write_bytes(externally_restored)
            with self.assertRaisesRegex(ValueError, 'Preserve the existing'):
                registry.inline_enroll(owner, self.root, identity, **options)
            self.assertEqual(config.read_bytes(), externally_restored)
            bridge.configure('disable', self.root, expected=exact)
            bridge.configure('enable', self.root, app=app, launcher=launcher, binding=binding, operation_id=operation+'-retry')
            self.assertEqual(registry.inline_enroll(owner, self.root, identity, **options)['integration'], 'ENABLED')
            self.assertTrue(owner.get(owner.read(),key)['activated'])


@unittest.skipUnless(os.name == 'nt', 'requires local NTFS')
class WindowsProjectScopeTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve() / 'original'
        self.root.mkdir()

    def test_handles_keep_root_identity_and_release_it_on_close(self):
        scope = ProjectScope(self.root)
        self.addCleanup(scope.close)
        expected = scope.durable_identity()
        self.assertEqual(len(expected), 3)
        self.assertGreater(expected[1], 0)
        self.assertGreater(expected[2], 0)
        peer = ProjectScope(self.root, expected=expected)
        peer.close()
        with scope.activate():
            with self.assertRaises(PermissionError):
                self.root.rename(self.root.with_name('while-open'))
        scope.close()
        with self.assertRaises(ContractError):
            scope.check()
        moved = self.root.with_name('retired')
        self.root.rename(moved)
        self.root.mkdir()
        with self.assertRaises(ContractError):
            ProjectScope(self.root, expected=expected)
        reopened = ProjectScope(moved, expected=expected)
        reopened.close()

    def test_operation_holds_its_own_namespace_after_scope_closes(self):
        scope = ProjectScope(self.root)
        self.addCleanup(scope.close)
        child = self.root / 'working'
        child.mkdir()
        directory = scope.windows_directory(child, source=True)
        try:
            scope.close()
            with self.assertRaises(PermissionError):
                self.root.rename(self.root.with_name('before-release'))
            with self.assertRaises(ContractError):
                scope.windows_directory(child, source=True)
        finally:
            directory.close()
        self.root.rename(self.root.with_name('after-release'))

    def test_reparse_root_is_not_admitted(self):
        import subprocess
        alias = self.root.with_name('junction')
        result = subprocess.run(['cmd.exe','/d','/c','mklink','/j',str(alias),str(self.root)],
                                capture_output=True,check=False)
        if result.returncode:
            self.skipTest('Host could not create the synthetic NTFS junction')
        self.addCleanup(alias.rmdir)
        with self.assertRaises((ContractError, OSError)):
            ProjectScope(alias)


if __name__ == '__main__':
    unittest.main()
