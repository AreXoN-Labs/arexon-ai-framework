"""PI10 project-scoped lifecycle and native permission preservation."""
from pathlib import Path
import tempfile
import tomllib
import unittest

from tools import codex_project


class NativePermissionTests(unittest.TestCase):
    def setUp(self):
        self.body = codex_project._server_block(
            Path('/synthetic/project'), Path('/synthetic/app'), Path('/synthetic/entry'), True)
        self.original = b'model = "synthetic"\n'
        _, self.enabled = codex_project._plan(self.original, 'enable', self.body)

    def test_native_tool_approval_survives_disable_and_enable(self):
        policy = b'\n[mcp_servers.arexon_lite.tools.arexon_memory_read]\napproval_mode = "approve"\n'
        native = self.enabled.replace(codex_project._END, policy+codex_project._END)
        self.assertEqual(codex_project._plan(native, 'status', None), ('ENABLED', native))
        status, disabled = codex_project._plan(native, 'disable', None)
        self.assertEqual(status, 'DISABLED')
        self.assertFalse(tomllib.loads(disabled.decode())['mcp_servers']['arexon_lite']['enabled'])
        self.assertIn(policy, disabled)
        self.assertEqual(codex_project._plan(disabled, 'enable', self.body), ('ENABLED', native))

    def test_native_append_outside_marker_keeps_byte_exact_policy(self):
        policy = b'\n[mcp_servers.arexon_lite.tools.arexon_support]\napproval_mode = "prompt"\n'
        native = self.enabled+policy
        _, disabled = codex_project._plan(native, 'disable', None)
        self.assertTrue(disabled.endswith(policy))
        self.assertEqual(codex_project._plan(disabled, 'enable', self.body), ('ENABLED', native))

    def test_native_policy_does_not_authorize_transport_drift(self):
        policy = b'\n[mcp_servers.arexon_lite.tools.arexon_support]\napproval_mode = "approve"\n'
        attack = (self.enabled+policy).replace(b'/synthetic/entry', b'/different/entry')
        with self.assertRaises(ValueError):
            codex_project._plan(attack, 'status', None)
        unknown = (self.enabled+policy).replace(b'arexon_support]', b'not_owned]')
        with self.assertRaises(ValueError):
            codex_project._plan(unknown, 'status', None)

    def test_unknown_tool_settings_are_preserved_by_refusal(self):
        unexpected = b'\n[mcp_servers.arexon_lite.tools.arexon_support]\napproval_mode = "approve"\nextra = true\n'
        with self.assertRaises(ValueError):
            codex_project._plan(self.enabled+unexpected, 'disable', None)


class NativeSkillTests(unittest.TestCase):
    def test_enable_is_idempotent_and_disable_removes_only_owned_skill(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            self.assertEqual(codex_project.sync_native_skill(root, True), 'INSTALLED')
            skill = root/'.agents/skills/arexon-specialist-and-memory/SKILL.md'
            before = skill.read_bytes()
            self.assertEqual(codex_project.sync_native_skill(root, True), 'PRESENT')
            self.assertEqual(skill.read_bytes(), before)
            other = skill.with_name('notes.md')
            other.write_text('Project notes')
            self.assertEqual(codex_project.sync_native_skill(root, False), 'REMOVED')
            self.assertFalse(skill.exists())
            self.assertEqual(other.read_text(), 'Project notes')

    def test_edit_and_copy_are_not_claimed_or_removed(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp).resolve()/'source'
            target = source.with_name('target')
            source.mkdir()
            target.mkdir()
            codex_project.sync_native_skill(source, True)
            rel = Path('.agents/skills/arexon-specialist-and-memory/SKILL.md')
            (target/rel).parent.mkdir(parents=True)
            saved = (source/rel).read_bytes()
            (target/rel).write_bytes(saved)
            (source/rel).write_bytes(saved+b'\nOwner edit.\n')
            for root in (source, target):
                self.assertEqual(codex_project.sync_native_skill(root, False), 'PRESERVED')
                self.assertTrue((root/rel).exists())

    def test_redirected_parent_cannot_escape_the_project(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()/'root'
            external = root.with_name('external')
            root.mkdir()
            external.mkdir()
            (root/'.agents').symlink_to(external, target_is_directory=True)
            self.assertEqual(codex_project.sync_native_skill(root, True), 'UNAVAILABLE')
            self.assertEqual(list(external.iterdir()), [])


class HybridObservationTests(unittest.TestCase):
    def test_gateway_delivery_only_and_projection_can_stay_unchanged(self):
        import json
        from tools.session_monitor import SessionMonitor

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            self.assertEqual(codex_project.sync_native_skill(root,True), 'INSTALLED')
            skill = root.joinpath(*codex_project._SKILL_DIR,'SKILL.md').read_bytes()
            full, metrics = (SessionMonitor('fixture',metrics_only=flag) for flag in (False,True))
            for observer in (full,metrics):
                for payload in (
                        {'type':'custom_tool_call','call_id':'call-1'},
                        {'type':'custom_tool_call_output','call_id':'call-1',
                         'output':[{'text':skill.decode()}]}):
                    observer.accept(json.dumps({'type':'response_item','payload':payload}).encode())
            observation = full.report()['hybrid_observation']
            self.assertEqual(observation['owned_gateway_output_events'],1)
            self.assertEqual(observation['owned_gateway_output_bytes'],len(skill))
            self.assertIsNone(observation['native_selection'])
            self.assertIsNone(observation['native_fallback'])
            self.assertIsNone(metrics.report()['hybrid_observation'])


class SkillGitTests(unittest.TestCase):
    def test_partial_ignore_never_creates_untracked_skill_journal(self):
        import subprocess
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            subprocess.run(['git','-C',str(root),'init','-q'],check=True)
            relative = '/'.join(codex_project._SKILL_DIR)
            exclude = root/'.git/info/exclude'
            exclude.write_text('/'+relative+'/SKILL.md\n')
            self.assertEqual(codex_project.sync_native_skill(root,True), 'UNAVAILABLE')
            self.assertFalse((root/'.agents').exists())
            exclude.write_text('/'+relative+'/\n')
            self.assertEqual(codex_project.sync_native_skill(root,True), 'INSTALLED')
            found=subprocess.check_output(['git','-C',str(root),'status','--porcelain'])
            self.assertEqual(found,b'')
