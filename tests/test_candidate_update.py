"""Actual offline lifecycle/C09/config tests; explicit admitted fixtures required.

Run directly with retained Python -I -S -B, AREXON_BASELINE_APP,
AREXON_UPDATE_WHEEL and AREXON_UPDATE_PROFILE. No build, download, source fallback,
Codex invocation, global configuration edit or mutation of the baseline app.
"""
from dataclasses import FrozenInstanceError
import base64
import csv
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import pickle
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


class CandidateUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (sys.flags.isolated and sys.flags.no_site) or sys.flags.optimize:
            raise RuntimeError('Actual C09 tests need retained Python -I -S -B without -O')
        required = ('AREXON_BASELINE_APP', 'AREXON_UPDATE_WHEEL', 'AREXON_UPDATE_PROFILE')
        if not all(os.environ.get(key) for key in required):
            raise RuntimeError('Explicit baseline app, pinned wheel and closed profile required')
        cls.tool = load('candidate_update_under_test', ROOT / 'tools/update_candidate.py')
        cls.app = Path(os.environ[required[0]]).absolute()
        cls.wheel = Path(os.environ[required[1]]).absolute()
        cls.profile = os.environ[required[2]]
        cls.pin = digest(cls.wheel.read_bytes())
        lifecycle, bootstrap = cls.tool._helpers()
        cls.baseline = cls.tool._admit(cls.app, lifecycle, bootstrap)
        lifecycle.read_wheel(cls.wheel, cls.pin, profile=cls.profile)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='arexon-update-', dir='/private/tmp')
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.controls = self.base / 'controls'; self.controls.mkdir(mode=0o700)
        self.config = self.controls / 'config.json'
        self.original = json.dumps(dict(app=str(self.app), owner_setting='preserve me'), indent=2).encode()
        self.config.write_bytes(self.original)
        self.target = self.base / 'new-app'
        self.host = self.tool.CandidateUpdates(self.config)

    def plan(self, *, operation='update-1', pin=None, target=None):
        return self.host.prepare_update(self.wheel, target or self.target, pin or self.pin,
            self.profile, digest(self.original), operation)

    def apply_update(self, **kwargs):
        plan = self.plan(**kwargs)
        return self.host.apply(plan, self.host.authorize(plan))

    def test_runtime_boundary_change_rejects_live_plan_without_a_switch(self):
        class RuntimeWitness:
            marker = 'qualified'
            def boundary(inner):
                return inner.marker
            def verify(inner, app, profile):
                lifecycle, bootstrap = self.tool._helpers()
                return self.tool._admit(app,lifecycle,bootstrap,profile=profile)
            def install(inner, *args):
                self.fail('Changed runtime must not install a wheel')
        runtime = RuntimeWitness()
        self.host = self.tool.CandidateUpdates(self.config,runtime_ops=runtime)
        plan = self.plan()
        authorization = self.host.authorize(plan)
        runtime.marker = 'changed'
        with self.assertRaisesRegex(self.tool.UpdateError,'RUNTIME_BOUNDARY_DRIFT'):
            self.host.apply(plan,authorization)
        self.assertEqual(self.config.read_bytes(),self.original)
        self.assertFalse(self.target.exists())

    def test_runtime_reuse_refuses_retained_application_of_another_wheel(self):
        class RuntimeWitness:
            def boundary(inner):
                return 'qualified'
            def verify(inner, app, profile):
                lifecycle, bootstrap = self.tool._helpers()
                return self.tool._admit(app,lifecycle,bootstrap,profile=profile)
        lifecycle, _ = self.tool._helpers()
        current = self.base/'current-app'
        lifecycle.install(self.wheel,current,self.pin,profile=self.profile)
        self.original = json.dumps({'app':str(current)},indent=2).encode()
        self.config.write_bytes(self.original)
        old = (self.app/'.arexon-admission.json').read_bytes()
        self.host = self.tool.CandidateUpdates(self.config,runtime_ops=RuntimeWitness())
        with self.assertRaisesRegex(self.tool.UpdateError,'ARTIFACT_DRIFT'):
            self.plan(target=self.app)
        self.assertEqual(self.config.read_bytes(),self.original)
        self.assertEqual((self.app/'.arexon-admission.json').read_bytes(),old)

    def test_distribution_preflight_reports_exact_wheel_and_never_installs(self):
        lifecycle, _ = self.tool._helpers()
        before = set(self.base.iterdir())
        result = lifecycle.preflight(self.wheel, self.target, self.pin, profile=self.profile)
        self.assertEqual(result['artifact_digest'], self.pin)
        self.assertEqual(result['application_version'], self.wheel.name.split('-')[1])
        self.assertEqual(result['status'], 'PRECONDITIONS_CHECKED')
        self.assertEqual(result['installation'], 'NOT_RUN')
        self.assertEqual(result['publisher_authentication'], 'NOT_RUN')
        with self.assertRaises(ValueError):
            lifecycle.preflight(self.wheel, self.target, digest(b'wrong'), profile=self.profile)
        with self.assertRaises(ValueError):
            lifecycle.preflight(self.wheel, self.controls, self.pin, profile=self.profile)
        self.assertEqual(set(self.base.iterdir()), before)

    def assert_code(self, code, callback):
        with self.assertRaises(self.tool.UpdateError) as caught:
            callback()
        self.assertEqual(caught.exception.code, code)

    def test_discovery_and_verified_plan_are_read_only_and_immutable(self):
        before = {p.name for p in self.controls.iterdir()}
        self.assertEqual(self.host.discover()['status'], 'BASELINE')
        plan = self.plan()
        view = plan.describe()
        self.assertEqual(view['wheel_digest'], self.pin)
        self.assertEqual(view['current_config_digest'], digest(self.original))
        self.assertEqual(view['authority'], 'NOT_GRANTED_BY_PLAN')
        view['new_target'] = 'edited returned data'
        self.assertEqual(plan.describe()['new_target'], str(self.target))
        with self.assertRaises(FrozenInstanceError):plan.kind = 'ROLLBACK'
        with self.assertRaises(TypeError):pickle.dumps(plan)
        self.assertEqual({p.name for p in self.controls.iterdir()}, before)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_missing_adapter_is_refused_before_daily_pointer_publication(self):
        if self.profile != 'daily-local':
            self.skipTest('The adapter requirement applies to the daily-local profile')
        lifecycle, _ = self.tool._helpers()
        layout = self.base / 'adapter-layout'
        for name in lifecycle.DAILY_ADAPTER_FILES:
            destination = layout / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, destination)
        updater = load('isolated_adapter_update_under_test', layout / 'tools/update_candidate.py')
        host = updater.CandidateUpdates(self.config)
        required = layout / 'tools/codex_project.py'
        required.unlink()
        with self.assertRaises(updater.UpdateError) as rejected:
            host.prepare_update(self.wheel, self.target, self.pin, self.profile,
                                digest(self.original), 'missing-before-plan')
        self.assertEqual(rejected.exception.code, 'ADAPTER_INCOMPLETE')
        self.assertFalse(self.target.exists())
        self.assertEqual(self.config.read_bytes(), self.original)

        shutil.copyfile(ROOT / 'tools/codex_project.py', required)
        plan = host.prepare_update(self.wheel, self.target, self.pin, self.profile,
                                   digest(self.original), 'missing-after-plan')
        authorization = host.authorize(plan)
        (layout / 'src/arexon/contracts/__init__.py').unlink()
        with self.assertRaises(updater.UpdateError) as rejected:
            host.apply(plan, authorization)
        self.assertEqual(rejected.exception.code, 'ADAPTER_INCOMPLETE')
        self.assertFalse(self.target.exists())
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertFalse((self.controls / 'candidate-update.json').exists())

    def test_actual_install_admission_switch_idempotency_and_original_app_preserved(self):
        result = self.apply_update()
        self.assertEqual(result['status'], 'UPDATED')
        self.assertFalse(result['automatic_replay'])
        self.assertEqual(json.loads(self.config.read_bytes()),
                         dict(app=str(self.target), owner_setting='preserve me'))
        self.assertEqual(self.host.discover()['status'], 'VERIFIED')
        child = subprocess.run([sys.executable, '-I', '-S', '-B',
            str(self.target / 'arexon_bootstrap.py'), '--version'], capture_output=True, timeout=60)
        self.assertEqual(child.returncode, 0, child.stdout + child.stderr)
        self.assertIn(b'AreXoN', child.stdout)
        before = self.config.read_bytes()
        repeat = self.apply_update()
        self.assertEqual(repeat['status'], 'UNCHANGED')
        self.assertEqual(self.config.read_bytes(), before)
        lifecycle, bootstrap = self.tool._helpers()
        self.assertEqual(self.tool._admit(self.app, lifecycle, bootstrap), self.baseline)

    def test_explicit_rollback_restores_exact_previous_config_and_rechecks_previous_c09(self):
        self.apply_update()
        after = self.config.read_bytes()
        plan = self.host.prepare_rollback(digest(after), 'rollback-1', 'update-1')
        self.assertEqual(plan.describe()['destination_app']['app'], str(self.app))
        result = self.host.apply(plan, self.host.authorize(plan))
        self.assertEqual(result['status'], 'ROLLED_BACK')
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertTrue((self.target / '.arexon-admission.json').is_file())
        repeat = self.host.prepare_rollback(digest(after), 'rollback-1', 'update-1')
        self.assertEqual(self.host.apply(repeat, self.host.authorize(repeat))['status'], 'UNCHANGED')

    def test_no_json_authority_foreign_plan_or_reused_live_ticket(self):
        plan = self.plan()
        self.assert_code('LIVE_AUTHORIZATION_REQUIRED', lambda:self.host.apply(plan, {'approved':True}))
        foreign = self.tool.CandidateUpdates(self.config)
        self.assert_code('UNADMITTED_PLAN', lambda:foreign.authorize(plan))
        authority = self.host.authorize(plan)
        with self.assertRaises(TypeError):pickle.dumps(authority)
        self.assertEqual(self.host.apply(plan, authority)['status'], 'UPDATED')
        self.assert_code('UNADMITTED_PLAN', lambda:self.host.apply(plan, authority))

    def test_owner_edit_after_plan_prevents_all_installation_effects_and_consumes_authority(self):
        plan = self.plan(); authority = self.host.authorize(plan)
        edited = b'{"app":"' + str(self.app).encode() + b'","owner_setting":"changed"}'
        self.config.write_bytes(edited)
        self.assert_code('CONFIG_PRECONDITION_FAILED', lambda:self.host.apply(plan, authority))
        self.assertFalse(self.target.exists())
        self.assertEqual(self.config.read_bytes(), edited)
        self.assert_code('UNADMITTED_PLAN', lambda:self.host.apply(plan, authority))

    def test_another_valid_c09_app_at_same_path_cannot_replace_the_reviewed_baseline(self):
        lifecycle, _ = self.tool._helpers()
        previous = self.base / 'previous-app'
        lifecycle.install(self.wheel, previous, self.pin, profile=self.profile)
        self.original = json.dumps(dict(app=str(previous), owner_setting='preserve me')).encode()
        self.config.write_bytes(self.original)
        plan = self.plan(); authority = self.host.authorize(plan)
        previous.rename(self.base / 'retained-previous-app')
        lifecycle.install(self.wheel, previous, self.pin, profile=self.profile)
        self.assert_code('APP_DRIFT', lambda:self.host.apply(plan, authority))
        self.assertFalse(self.target.exists())
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_wrong_digest_unknown_profile_and_existing_target_have_no_effects(self):
        self.assert_code('ARTIFACT_DRIFT', lambda:self.plan(pin='sha256:' + '0' * 64))
        with self.assertRaises(ValueError):
            self.host.prepare_update(self.wheel, self.target, self.pin, 'not-a-profile',
                                     digest(self.original), 'unknown')
        self.target.mkdir(); owner = self.target / 'owner.txt'; owner.write_bytes(b'owner')
        with self.assertRaises(ValueError):self.plan()
        self.assertEqual(owner.read_bytes(), b'owner')
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertFalse((self.controls / self.tool.RECEIPT).exists())

    def test_wheel_mutation_after_approval_is_revalidated_before_install(self):
        wheel = self.base / 'candidate.whl'; shutil.copyfile(self.wheel, wheel)
        plan = self.host.prepare_update(wheel, self.target, self.pin, self.profile,
                                        digest(self.original), 'update-1')
        authority = self.host.authorize(plan)
        with wheel.open('ab') as stream:stream.write(b'changed after approval')
        self.assert_code('ARTIFACT_DRIFT', lambda:self.host.apply(plan, authority))
        self.assertFalse(self.target.exists())
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_actual_staged_install_failure_admission_is_partial_with_previous_pointer_preserved(self):
        # A closed wheel with a harmless edited bootstrap and coherent RECORD.
        # The trusted original bootstrap rejects that identity before loading it.
        with zipfile.ZipFile(self.wheel) as archive:
            data = {name:archive.read(name) for name in archive.namelist()}
        data['arexon_bootstrap.py'] += b'\n# controlled identity-drift fixture\n'
        record_name = next(name for name in data if name.endswith('.dist-info/RECORD'))
        rows = []
        for name, raw in sorted(data.items()):
            rows.append([name, '', ''] if name == record_name else [name,
                'sha256=' + base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).rstrip(b'=').decode(),
                str(len(raw))])
        stream = io.StringIO(); csv.writer(stream, lineterminator='\n').writerows(rows)
        data[record_name] = stream.getvalue().encode()
        wheel = self.base / 'drift.whl'
        with zipfile.ZipFile(wheel, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for name, raw in sorted(data.items()):archive.writestr(name, raw)
        plan = self.host.prepare_update(wheel, self.target, digest(wheel.read_bytes()), self.profile,
                                        digest(self.original), 'drift-stage')
        result = self.host.apply(plan, self.host.authorize(plan))
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(result['effects'], 'UNKNOWN_RECONCILE_REQUIRED')
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertTrue((self.target / '.arexon-admission.json').is_file())
        self.assertFalse((self.controls / self.tool.RECEIPT).exists())
        with self.assertRaises(ValueError):
            self.host.prepare_update(wheel, self.target, digest(wheel.read_bytes()), self.profile,
                                     digest(self.original), 'drift-stage')

    def test_replaced_config_root_or_destination_parent_invalidates_frozen_plan(self):
        plan = self.plan(); authority = self.host.authorize(plan)
        moved = self.base / 'former-controls'; self.controls.rename(moved)
        self.controls.mkdir(); self.config.write_bytes(self.original)
        self.assert_code('CONFIG_ROOT_DRIFT', lambda:self.host.apply(plan, authority))
        self.assertFalse(self.target.exists())
        self.assertEqual(self.config.read_bytes(), self.original)
        parent = self.base / 'targets'; parent.mkdir()
        plan = self.plan(operation='update-other', target=parent / 'candidate')
        authority = self.host.authorize(plan)
        parent.rename(self.base / 'former-targets'); parent.mkdir()
        self.assert_code('TARGET_PARENT_DRIFT', lambda:self.host.apply(plan, authority))
        self.assertFalse((parent / 'candidate').exists())

    def test_config_receipt_and_target_symlinks_are_rejected_without_touching_owner_data(self):
        outside = self.base / 'owner.json'; outside.write_bytes(self.original)
        self.config.unlink(); self.config.symlink_to(outside)
        with self.assertRaises((ValueError, OSError)):self.plan()
        self.config.unlink(); self.config.write_bytes(self.original)
        self.target.symlink_to(self.app, target_is_directory=True)
        with self.assertRaises(ValueError):self.plan()
        self.target.unlink()
        (self.controls / self.tool.RECEIPT).symlink_to(outside)
        with self.assertRaises((ValueError, OSError)):self.plan()
        self.assertEqual(outside.read_bytes(), self.original)
        self.assertFalse(self.target.exists())

    def test_c09_payload_drift_blocks_rollback_and_never_switches_pointer(self):
        # A separate small owned install stands in for the previous application;
        # the externally frozen baseline is never mutated by any negative test.
        lifecycle, _ = self.tool._helpers()
        previous = self.base / 'previous-app'
        lifecycle.install(self.wheel, previous, self.pin, profile=self.profile)
        self.original = json.dumps(dict(app=str(previous), owner_setting='preserve me')).encode()
        self.config.write_bytes(self.original)
        self.apply_update()
        after = self.config.read_bytes()
        code = previous / 'arexon/__init__.py'; code.write_bytes(code.read_bytes() + b'\n# owner changed\n')
        with self.assertRaises(ValueError):
            self.host.prepare_rollback(digest(after), 'rollback-1', 'update-1')
        self.assertEqual(self.config.read_bytes(), after)
        self.assertIn(b'owner changed', code.read_bytes())

    def test_owner_config_edit_after_update_blocks_rollback_and_inspection_is_partial(self):
        self.apply_update()
        edited = self.config.read_bytes() + b'\n'
        self.config.write_bytes(edited)
        with self.assertRaises(ValueError):
            self.host.prepare_rollback(digest(edited), 'rollback-1', 'update-1')
        self.assertEqual(self.host.discover()['status'], 'PARTIAL')
        self.assertEqual(self.config.read_bytes(), edited)

    def test_failure_after_intent_publication_preserves_both_apps_and_never_replays(self):
        plan = self.plan()
        def stop(phase, path):
            if phase == 'AFTER_PUBLISH' and path == self.tool.RECEIPT:
                raise RuntimeError('controlled interruption after intent')
        result = self.host.apply(plan, self.host.authorize(plan), on_event=stop)
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertTrue((self.target / '.arexon-admission.json').exists())
        before = (self.controls / self.tool.RECEIPT).read_bytes()
        self.assertEqual(self.host.discover()['status'], 'PARTIAL')
        with self.assertRaises(ValueError):self.plan()
        self.assertEqual((self.controls / self.tool.RECEIPT).read_bytes(), before)
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_unacknowledged_pointer_switch_is_partial_even_when_after_bytes_match(self):
        plan = self.plan()
        def stop(phase, path):
            if phase == 'AFTER_PUBLISH' and path == self.config.name:
                raise RuntimeError('controlled interruption before journal acknowledgement')
        result = self.host.apply(plan, self.host.authorize(plan), on_event=stop)
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(json.loads(self.config.read_bytes())['app'], str(self.target))
        self.assertEqual(self.host.discover()['status'], 'PARTIAL')
        with self.assertRaises(ValueError):
            self.host.prepare_rollback(digest(self.config.read_bytes()), 'rollback-1', 'update-1')

    def test_racing_owner_config_is_retained_and_unknown_effects_are_not_rolled_back(self):
        plan = self.plan(); edited = self.original + b'\nowner edit'
        def race(phase, path):
            if phase == 'AFTER_PUBLISH' and path == self.tool.RECEIPT:
                self.config.write_bytes(edited)
        result = self.host.apply(plan, self.host.authorize(plan), on_event=race)
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(self.config.read_bytes(), edited)
        self.assertTrue(self.target.exists())
        self.assertFalse(result['automatic_replay'])

    def test_post_publication_control_io_failure_remains_partial_for_update_and_rollback(self):
        outside = self.base / 'owner.txt'; outside.write_bytes(b'owner data')
        def redirected(phase, path):
            if phase == 'AFTER_PUBLISH' and path == self.config.name:
                self.config.unlink(); self.config.symlink_to(outside)
        plan = self.plan()
        result = self.host.apply(plan, self.host.authorize(plan), on_event=redirected)
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(outside.read_bytes(), b'owner data')
        self.assertTrue(self.config.is_symlink())
        # A separate new owned config root is needed: the first partial receipt
        # must not be hidden or reset to obtain a successful second operation.
        second = self.base / 'second-controls'; second.mkdir()
        self.config = second / 'config.json'; self.config.write_bytes(self.original)
        self.host = self.tool.CandidateUpdates(self.config)
        self.target = self.base / 'second-app'
        self.apply_update()
        plan = self.host.prepare_rollback(digest(self.config.read_bytes()), 'rollback-1', 'update-1')
        result = self.host.apply(plan, self.host.authorize(plan), on_event=redirected)
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(result['effects'], 'UNKNOWN_RECONCILE_REQUIRED')
        self.assertTrue(self.config.is_symlink())
        self.assertEqual(outside.read_bytes(), b'owner data')

    def test_edited_receipt_cannot_authorize_an_arbitrary_rollback_target(self):
        self.apply_update()
        receipt = self.controls / self.tool.RECEIPT
        data = json.loads(receipt.read_bytes()); data['before_app']['app'] = str(self.target)
        receipt.write_text(json.dumps(data))
        after = self.config.read_bytes()
        with self.assertRaises(ValueError):
            self.host.prepare_rollback(digest(after), 'rollback-1', 'update-1')
        self.assertEqual(self.config.read_bytes(), after)

    def test_uninstall_staged_candidate_after_rollback_uses_existing_owned_lifecycle(self):
        self.apply_update()
        plan = self.host.prepare_rollback(digest(self.config.read_bytes()), 'rollback-1', 'update-1')
        self.host.apply(plan, self.host.authorize(plan))
        lifecycle, bootstrap = self.tool._helpers()
        self.assertEqual(lifecycle.uninstall(self.target)['state'], 'REMOVED')
        self.assertFalse(self.target.exists())
        self.assertEqual(self.tool._admit(self.app, lifecycle, bootstrap), self.baseline)
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_cli_inspect_exit_success_and_partial_diagnostics_nonzero(self):
        args = [sys.executable, '-I', '-S', '-B', str(ROOT / 'tools/update_candidate.py'),
                '--config', str(self.config), 'inspect']
        result = subprocess.run(args, capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'BASELINE')
        self.config.write_bytes(b'not valid config')
        result = subprocess.run(args, capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 6, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'PARTIAL')


if __name__ == '__main__':
    unittest.main(verbosity=2)
