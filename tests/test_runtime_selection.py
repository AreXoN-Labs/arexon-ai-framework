"""Regression for a release-selected private interpreter."""
import hashlib
import sys
import json
from pathlib import Path
import tempfile
import unittest

from tools import codex_integration_entry, macos_delivery, runtime_selection


def pin(path):
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


class RuntimeSelectionTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.app = self.home / "versions" / ("a" * 64) / "app"
        self.app.mkdir(parents=True, mode=0o700)
        self.release = self.app.parent / "delivery.json"
        self.runtime = self.home / "runtimes" / ("b" * 64) / "bin" / "python3.14"
        for directory in (self.home / "runtimes", self.runtime.parent.parent, self.runtime.parent):
            directory.mkdir(mode=0o700)
        self.runtime.write_bytes(b"synthetic executable")
        self.runtime.chmod(0o700)
        self.admission = self.app / ".arexon-admission.json"
        self.admission.write_text(json.dumps({"runtime": {
            "executable": str(self.runtime),
            "base_prefix": str(self.runtime.parent.parent),
            "executable_digest": pin(self.runtime),
        }}))
        self.admission.chmod(0o600)
        self.anchor = self.home / "runtime-anchor.json"
        control_program = Path(sys.executable).resolve()
        self.anchor.write_text(json.dumps({
            "command": str(control_program), "executable_digest": pin(control_program),
        }))
        self.anchor.chmod(0o600)

    def publish_receipt(self, value):
        self.release.write_text(json.dumps(value))
        self.release.chmod(0o600)
        self.release.parent.chmod(0o700)

    def test_selects_versioned_runtime_and_refuses_interpreter_drift(self):
        self.publish_receipt({"runtime": {"id": "b" * 64, "executable_digest": pin(self.runtime)}})
        self.assertEqual(runtime_selection.executable(self.app), str(self.runtime))
        self.runtime.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "digest"):
            runtime_selection.executable(self.app)

    def test_legacy_release_retains_running_interpreter(self):
        self.publish_receipt({})
        self.admission.write_text(json.dumps({"runtime": {"executable": str(Path(sys.executable).resolve())}}))
        self.assertEqual(runtime_selection.executable(self.app), sys.executable)

    def test_missing_runtime_receipt_cannot_downgrade_a_versioned_release(self):
        self.publish_receipt({})
        with self.assertRaisesRegex(ValueError, "Missing versioned runtime"):
            runtime_selection.executable(self.app)

    def test_refuses_a_receipt_that_names_a_different_application_runtime(self):
        self.publish_receipt({"runtime": {"id": "b" * 64, "executable_digest": pin(self.runtime)}})
        self.admission.write_text('{"runtime":{"executable":"/tmp/elsewhere"}}')
        with self.assertRaisesRegex(ValueError, "application admission"):
            runtime_selection.executable(self.app)

    def test_selector_uses_one_snapshot_even_if_the_pointer_changes(self):
        control = self.home / "codex-control"
        control.mkdir(mode=0o700)
        (control / "codex-integration.json").touch()
        pointer = self.home / "active.json"
        pointer.write_text(json.dumps({"app": str(self.app)}))
        pointer.chmod(0o600)
        (self.app.parent / "adapter/tools").mkdir(parents=True)
        helper = self.app.parent / "adapter/tools/macos_delivery.py"
        helper.write_text(
            "import json\n"
            "def active(home):\n"
            "    raise AssertionError('Do not re-read the selector')\n"
            "def app_release(home, app):\n"
            "    with (home/'active.json').open('w') as stream:\n"
            "        json.dump({'app':'a different release'}, stream)\n"
            "    return app, app.parent/'adapter', json.loads((app.parent/'delivery.json').read_text())\n"
            "def check_adapter(adapter, pins):\n"
            "    pass\n"
        )
        helper.chmod(0o600)
        self.publish_receipt({"sha256": "sha256:" + self.app.parent.name, "adapter": {
            "tools/macos_delivery.py": pin(helper), "tools/automatic_codex.py": "fixture",
        }})
        app, adapter, _ = codex_integration_entry.selected_delivery(self.home)
        self.assertEqual(app, self.app)
        self.assertNotEqual(json.loads(pointer.read_text())["app"], str(app))

    def test_versioned_runtime_requires_the_stable_transport_anchor(self):
        self.publish_receipt({"runtime": {"id": "b" * 64, "executable_digest": pin(self.runtime)}})
        self.anchor.unlink()
        with self.assertRaisesRegex(ValueError, "transport anchor"):
            runtime_selection.executable(self.app)

    def test_refuses_linked_runtime(self):
        self.publish_receipt({"runtime": {"id": "b" * 64, "executable_digest": pin(self.runtime)}})
        renamed = self.runtime.with_name("different")
        self.runtime.rename(renamed)
        self.runtime.symlink_to(renamed)
        with self.assertRaisesRegex(ValueError, "linked|unsafe"):
            runtime_selection.executable(self.app)


class LifecycleCoordinationTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()

    def test_dashboard_refuses_a_second_writer_or_active_version_switch(self):
        for lock in ({}, {"dashboard_writer": True}):
            with self.subTest(lock=lock), macos_delivery.lifecycle_lock(self.home, **lock):
                with self.assertRaisesRegex(ValueError, "Another AreXoN operation"):
                    macos_delivery.dashboard(self.home, [])
        self.assertFalse((self.home / "Performance Dashboard.html").exists())

    def test_rollback_refuses_a_changed_receipt_with_the_same_active_app(self):
        from unittest.mock import patch

        control = self.home / "active.json"
        receipt = self.home / "candidate-update.json"
        control.write_text('{"app":"synthetic"}')
        receipt.write_text('{"revision":1}')
        control.chmod(0o600)
        receipt.chmod(0o600)
        reviewed = macos_delivery.selection_snapshot(self.home)
        receipt.write_text('{"revision":2}')
        with patch.object(macos_delivery, "storage"):
            with self.assertRaisesRegex(ValueError, "changed since qualification"):
                macos_delivery.rollback(self.home, expected_selection=reviewed)
        self.assertEqual(control.read_text(), '{"app":"synthetic"}')
        self.assertEqual(receipt.read_text(), '{"revision":2}')
