"""Scoped macOS uninstall plans and confirmation boundaries."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / 'tools/macos_delivery.py'
SPEC = importlib.util.spec_from_file_location('macos_delivery', SOURCE)
delivery = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(delivery)


class UninstallTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.home = self.root / 'lite'
        self.home.mkdir(mode=0o700)

    def test_persistent_shortcut_survives_download_removal(self):
        adapter = self.root / 'download'
        (adapter / 'tools').mkdir(parents=True)
        (adapter / 'tools/macos_delivery.py').write_bytes(SOURCE.read_bytes())
        delivery.install_shortcut(self.home, adapter)
        (adapter / 'tools/macos_delivery.py').unlink()
        self.assertEqual(next(self.home.glob('uninstall-*.py')).read_bytes(), SOURCE.read_bytes())
        self.assertIn(b'uninstall --interactive', (self.home / 'Uninstall AreXoN Lite.command').read_bytes())

    def test_shared_usage_prevents_any_removal(self):
        with delivery.lifecycle_lock(self.home, usage=True, shared=True):
            with self.assertRaisesRegex(ValueError, 'Another AreXoN operation'):
                delivery.uninstall(self.home)

    def test_detects_legacy_use_without_blocking_plain_codex(self):
        bound = f'42 python3.14 -I -S {self.home}/versions/example/daily.py mcp-lite\n'
        with patch.object(delivery.subprocess, 'check_output', return_value=bound):
            with self.assertRaisesRegex(ValueError, 'Close sessions'):
                delivery.require_idle_installation(self.home)
        with patch.object(delivery.subprocess, 'check_output', return_value='42 /usr/local/bin/codex\n'):
            delivery.require_idle_installation(self.home)

    def test_data_cleanup_keeps_unknown_file_and_other_project(self):
        data = self.home / 'projects.json'
        delivery.write_new(data, b'{"format":1,"projects":[]}')
        unknown = self.home / 'private.txt'
        unknown.write_text('keep')
        outside = self.root / 'project.py'
        outside.write_text('keep')
        planned = delivery.owned_data(self.home)
        self.assertEqual(set(planned), {data})
        delivery.purge_data(self.home, planned)
        self.assertFalse(data.exists())
        self.assertEqual(unknown.read_text(), 'keep')
        self.assertEqual(outside.read_text(), 'keep')

    def test_rejects_changed_memory_and_unrelated_memory_file(self):
        state = self.home / 'memory/project-test'
        state.parent.mkdir(mode=0o700)
        state.mkdir(mode=0o700)
        memory = state / 'memory.json'
        payload = {'format': 'arexon-workspace-memory-1', 'retention': 'CURRENT_AND_PREVIOUS_EXPLICIT_FACTS'}
        body = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()
        snapshot = delivery.encoded({'payload': payload, 'checksum': 'sha256:' + hashlib.sha256(body).hexdigest()})
        delivery.write_new(memory, snapshot)
        planned = delivery.owned_data(self.home)
        (state / 'private.txt').write_text('keep')
        with self.assertRaisesRegex(ValueError, 'Unrecognized memory artifact'):
            delivery.purge_data(self.home, planned)
        self.assertEqual(memory.read_bytes(), snapshot)

    def test_data_preview_pin_is_bound_to_home_and_active_release(self):
        other = self.root / 'other'
        other.mkdir(mode=0o700)
        app = self.home / 'versions/known-install/app'
        self.assertNotEqual(delivery.data_plan_pin(self.home, (None, []), {}),
                            delivery.data_plan_pin(other, (None, []), {}))
        self.assertNotEqual(delivery.data_plan_pin(self.home, (None, []), {}),
                            delivery.data_plan_pin(self.home, ((app, '1.0'), [(app, '1.0')]), {}))

    def test_second_confirmation_required_for_data(self):
        plan = (None, [])
        with (patch.object(delivery, 'removal_plan', return_value=plan),
              patch.object(delivery, 'native_staging_plans', return_value=[]),
              patch.object(delivery, 'native_dialog', side_effect=['button returned:Remove with data', 'bad']),
              patch.object(delivery, 'uninstall') as uninstall):
            delivery.uninstall_flow(self.home, interactive=True)
        uninstall.assert_not_called()


if __name__ == '__main__':
    unittest.main()
