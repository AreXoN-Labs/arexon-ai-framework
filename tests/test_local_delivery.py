"""Private state, capability scope and unsigned release artifact checks."""

import importlib.util
import json
import os
import platform
from pathlib import Path
import plistlib
import subprocess
import tempfile
import tomllib
from types import SimpleNamespace
import unittest
import zipfile
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]


def tool(name):
    path=ROOT/'tools'/f'{name}.py'
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LocalDeliveryTests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory=Path(temporary.name).resolve()

    def test_codex_setup_only_adds_its_mcp_server(self):
        bridge = tool('codex_project')
        root = self.directory / 'project'
        app = self.directory / 'version'
        launcher = self.directory / 'daily.py'
        original = (b'approval_policy = "on-request"\n'
                    b'approvals_reviewer = "user"\n'
                    b'sandbox_mode = "workspace-write"\n'
                    b'[mcp_servers.other]\ncommand = "/fixture/other"\n')
        binding = ((1, 2, 3), root, self.directory / 'projects.json', 'sample')
        for binding_option in (None, binding):
            with self.subTest(scoped=binding_option is not None):
                block = bridge._server_block(root, app, launcher, False, binding=binding_option)
                expected_keys = {'command', 'args', 'cwd'} if binding_option is None else {
                    'command', 'args', 'required', 'startup_timeout_sec'}
                generated = tomllib.loads(block.decode())
                self.assertEqual(set(generated), {'mcp_servers'})
                self.assertEqual(set(generated['mcp_servers']), {bridge.NAME})
                self.assertEqual(set(generated['mcp_servers'][bridge.NAME]), expected_keys)
                status, joined = bridge._plan(original, 'enable', block)
                self.assertEqual(status, 'ENABLED')
                self.assertTrue(joined.startswith(original))
                expected = tomllib.loads(original.decode())
                expected['mcp_servers'].update(generated['mcp_servers'])
                self.assertEqual(tomllib.loads(joined.decode()), expected)
                self.assertEqual(bridge._plan(joined, 'disable', None), ('DISABLED', original))

    @unittest.skipIf(os.name == 'nt', 'POSIX process-scoped registry')
    def test_codex_session_override_has_no_approval_or_sandbox_keys(self):
        bridge = tool('codex_project')
        registry = tool('project_registry')
        override = registry.server_override(bridge, self.directory, self.directory / 'version',
                                            self.directory / 'daily.py')
        decoded = tomllib.loads(override)
        self.assertEqual(set(decoded), {'mcp_servers'})
        self.assertEqual(set(decoded['mcp_servers']), {bridge.NAME})

    def test_explicit_memory_rejects_another_git_workspace(self):
        memory=tool('project_memory')
        root=self.directory/'project'
        other=self.directory/'other'
        root.mkdir()
        (other/'.git').mkdir(parents=True)
        state=other/'private'
        state.mkdir(mode=0o700)
        with self.assertRaisesRegex(ValueError,'outside Git'):
            memory.open_memory(None,root,state,['README.md'])
        self.assertEqual(list(state.iterdir()),[])

    def test_framework_reports_scope_without_fabricated_scores(self):
        monitor=tool('monitor_report')
        evidence=monitor.framework_capabilities(ROOT/'docs/reports/capability-progress.csv')
        self.assertEqual({name:len(rows) for name,rows in evidence.items()},
                         {'SM01_CORE':18,'OPTIONAL_LOCAL':36})
        core=next(row for row in evidence['SM01_CORE'] if row['capability_id']=='UCF-056')
        self.assertIn('qualification_status',core)
        self.assertNotIn('score',core)

    def test_signing_request_requires_verified_shape_and_preserves_existing_request(self):
        release=tool('macos_release')
        wheel=self.directory/'fixture.whl'
        wheel.write_bytes(b'wheel fixture')
        destination=self.directory/'unsigned.json'
        release_lifecycle = SimpleNamespace(
            DAILY_VERSION='0.1.0a10.dev0',
            read_wheel=lambda *_args, **_kwargs: None,
            wheel_version=lambda *_args, **_kwargs: '0.1.0a9')
        with patch.object(release,'_lifecycle',return_value=release_lifecycle):
            result=release.prepare_signing_request(wheel,'1'*40,destination)
            prior=destination.read_bytes()
            with self.assertRaises(FileExistsError):
                release.prepare_signing_request(wheel,'2'*40,destination)
        self.assertEqual(result['provenance'],'CALLER_SUPPLIED_REVISION_NOT_VERIFIED')
        self.assertEqual(json.loads(prior)['revision'],'1'*40)
        self.assertEqual(destination.read_bytes(),prior)

    def test_release_request_rejects_development_versions(self):
        release = tool('macos_release')
        wheel = self.directory / 'development.whl'
        wheel.write_bytes(b'wheel fixture')
        destination = self.directory / 'unsigned.json'
        lifecycle = SimpleNamespace(
            read_wheel=lambda *_args, **_kwargs: None,
            wheel_version=lambda *_args, **_kwargs: '0.1.0a10.dev0+g0123456789ab')
        with patch.object(release, '_lifecycle', return_value=lifecycle):
            with self.assertRaisesRegex(ValueError, 'development artifact'):
                release.prepare_signing_request(wheel, '1' * 40, destination)
        self.assertFalse(destination.exists())

    def test_release_request_rejects_other_historical_alphas(self):
        release = tool('macos_release')
        wheel = self.directory / 'historical.whl'
        wheel.write_bytes(b'wheel fixture')
        destination = self.directory / 'unsigned.json'
        lifecycle = SimpleNamespace(
            DAILY_VERSION='0.1.0a10.dev0',
            read_wheel=lambda *_args, **_kwargs: None,
            wheel_version=lambda *_args, **_kwargs: '0.1.0a8')
        with patch.object(release, '_lifecycle', return_value=lifecycle):
            with self.assertRaisesRegex(ValueError, 'selected release candidate'):
                release.prepare_signing_request(wheel, '1'*40, destination)
        self.assertFalse(destination.exists())

    @unittest.skipUnless(platform.system() == 'Darwin' and platform.machine() == 'arm64',
                         'Actual public bootstrap target')
    def test_terminal_bootstrap_refuses_missing_trust_and_bad_tag_before_download(self):
        command = ['/bin/sh', str(ROOT/'tools/install_lite.sh')]
        env = dict(os.environ, HOME=str(self.directory))
        for tag, message in (('v0.1.0-alpha.4', 'trusted publisher directory'),
                             ('v0.1.0-alpha.4\nunexpected', 'unsupported character')):
            with self.subTest(tag=tag):
                result = subprocess.run(command+[tag, 'install'], env=env, text=True,
                                        capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertNotIn('Downloading', result.stdout)
                self.assertEqual(list(self.directory.iterdir()), [])

    def test_native_pkg_rejects_archive_digest_and_paths(self):
        wrapper = tool('build_macos_pkg')
        archive = self.directory/'fixture.zip'
        with zipfile.ZipFile(archive, 'w') as zip:
            entry = zipfile.ZipInfo(wrapper.ROOT+'/../unowned.txt')
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            zip.writestr(entry, 'synthetic data')
        with self.assertRaisesRegex(ValueError, 'verified SHA-256'):
            wrapper.archive_contents(archive, 'sha256:'+'1'*64)
        with self.assertRaisesRegex(ValueError, 'Unsupported archive entry'):
            wrapper.archive_contents(archive, wrapper.delivery.digest(archive.read_bytes()))
        self.assertEqual(list(self.directory.iterdir()), [archive])

    def test_runtime_choices_only_select_the_standard_framework(self):
        release=tool('macos_release')
        destination=self.directory/'choices.plist'
        with patch.object(release,'verify_runtime',return_value={'installed':False}):
            info=release.runtime_choices(self.directory/'fixture.pkg',destination)
        choices={row['choiceIdentifier']:row['attributeSetting'] for row in plistlib.loads(destination.read_bytes())}
        self.assertEqual([key for key,v in choices.items() if v],[release.PSF_FRAMEWORK_ID])
        self.assertFalse(info['system_install_performed'])
