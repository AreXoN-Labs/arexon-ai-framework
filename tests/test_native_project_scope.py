"""Model-free scope and startup regressions against the existing project APIs."""
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))

from arexon.contracts.validation import ContractError, identity
from arexon.policies import TrustedOperation
from arexon.policies import ProjectScope, scoped_directory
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
            self.assertEqual(run(self.root / 'details'), {})
            self.assertEqual(run(newcomer, 'resume'), {})
            self.assertEqual(set(run(newcomer)), {'systemMessage'})
            self.assertEqual(run(newcomer), {})
        self.assertEqual(cache.read_bytes(), hashlib.sha256(os.fsencode(newcomer)).hexdigest().encode()+b'\n')
        self.assertEqual(before, owner.path.read_bytes())
        self.assertEqual(list(newcomer.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
