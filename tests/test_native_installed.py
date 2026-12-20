"""Direct-file C09-installed qualification for the native-library/654 profile.

Use retained Python -I -S -B, AREXON_BASELINE_APP and AREXON_NATIVE_WHEEL.
Do not discover into source suites or use -O: C09 deliberately rejects that
runtime fingerprint. Decisions are explicit test fixtures, not AI quality proof.
Owned temporary projects and one temporary wheel installation are the only
mutation targets. No Codex process, transport, external corpus or model runs.
"""
from collections import Counter
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
COUNTS = dict(SKILL=360, AGENT=90, COMMAND=120, PROCEDURE=24,
              RULE=20, TEMPLATE=20, WORKFLOW=20)
MIXED_IDS = ['agent-python-engineer', 'specialist-python-asyncio',
             'rule-cancellation-propagation', 'procedure-task-context-refresh',
             'command-fix-python-cancellation', 'template-python-package-slice',
             'workflow-async-work-cancellation']


def digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class NativeInstalledTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (sys.flags.isolated and sys.flags.no_site) or sys.flags.optimize:
            raise RuntimeError('Direct retained Python -I -S -B without -O required')
        value = os.environ.get('AREXON_BASELINE_APP')
        if not value:
            raise RuntimeError('Explicit AREXON_BASELINE_APP required; no source fallback')
        cls.daily = load('native_installed_daily', ROOT / 'tools/daily.py')
        cls.app = cls.daily.admit(Path(value)).resolve()
        cls.canonical = json.loads((ROOT / 'src/arexon/library/source-manifest.json').read_bytes())
        cls.table = {row['id']: row for row in cls.canonical['entries']}
        if Counter(row['kind'] for row in cls.table.values()) != COUNTS:
            raise RuntimeError('This versioned suite requires the exact 654-entry source manifest')

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='arexon-native-', dir='/private/tmp')
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.root = self.base / 'project'
        self.root.mkdir(mode=0o700)
        self.user = self.root / 'user.txt'
        self.user.write_bytes(b'Unrelated synthetic user data: preserve exactly.\n')
        self.original_user = self.user.read_bytes()

    def call(self, args, *, project=None, app=None, success=True):
        result = subprocess.run(
            [sys.executable, '-I', '-S', '-B', str(ROOT / 'tools/daily.py'),
             '--app', str(app or self.app), '--project-root', str(project or self.root),
             *map(str, args)], capture_output=True, timeout=60)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def result(self, args, **kwargs):
        return json.loads(self.call(args, **kwargs).stdout)

    def closure(self, identifiers):
        selected = set(identifiers)
        pending = list(identifiers)
        while pending:
            for key in self.table[pending.pop()]['requires']:
                if key not in selected:
                    selected.add(key)
                    pending.append(key)
        return selected

    def decision(self, pin, task, *, identifiers=None):
        selected = MIXED_IDS if identifiers is None else identifiers
        return dict(catalog_digest=pin, task_digest=digest(task.encode()),
                    skills=[key for key in selected if self.table[key]['kind'] != 'AGENT'],
                    agents=[key for key in selected if self.table[key]['kind'] == 'AGENT'],
                    confidence='HIGH', reason='EXPLICIT TEST FIXTURE; NOT AI SELECTION')

    def write_decision(self, name, decision):
        path = self.base / name
        path.write_text(json.dumps(decision))
        return path

    def project_rows(self):
        first = self.result(['discover', '--limit', 2])
        rows = list(first['entries'])
        next_offset = first['next_offset']
        while next_offset is not None:
            page = self.result(['discover', '--limit', 2, '--offset', next_offset,
                                '--expected', first['catalog_digest']])
            self.assertEqual(page['catalog_digest'], first['catalog_digest'])
            rows.extend(page['entries'])
            next_offset = page['next_offset']
        self.assertEqual(len(rows), first['total'])
        self.assertEqual(len({row['id'] for row in rows}), len(rows))
        return first['catalog_digest'], {row['id']: row for row in rows}

    def assert_user_preserved(self):
        self.assertEqual(self.user.read_bytes(), self.original_user)

    def reconcile_frames(self, output, expected_ids):
        """Independent bytes/ReaderManifest checks, not a client-use receipt."""
        manifest = json.loads((output / 'manifest.json').read_bytes())
        context = json.loads((output / 'context.json').read_bytes())
        request = json.loads((output / 'request.json').read_bytes())
        self.assertEqual(digest((output / 'context.json').read_bytes()),
                         'sha256:' + manifest['context_sha256'])
        packet = request['packet']
        names = {row['name'] for row in packet['catalog']['skills']}
        names.update(row['name'] for row in packet['catalog']['agents'])
        self.assertEqual(names, set(expected_ids) | {'arexon-scope'})
        sources = {row['record_id']: row for row in packet['catalog']['sources']}
        groups = {key: [] for key in sources}
        for frame in context['frames']:
            self.assertIn(frame['source_id'], sources)
            groups[frame['source_id']].append(frame)
        total = 0
        for key, frames in groups.items():
            self.assertTrue(frames, key)
            source = sources[key]
            raw = bytearray()
            pages = []
            for ordinal, frame in enumerate(frames):
                chunk = frame['text'].encode('utf-8')
                self.assertEqual(frame['ordinal'], ordinal)
                self.assertEqual(frame['offset'], len(raw))
                self.assertEqual(frame['byte_length'], len(chunk))
                self.assertEqual(frame['chunk_digest'], digest(chunk))
                self.assertEqual(frame['source_digest'], source['digest'])
                self.assertEqual(frame['source_revision'], source['revision'])
                raw.extend(chunk)
                pages.append({field: frame[field] for field in
                              ('ordinal', 'offset', 'byte_length', 'chunk_digest')})
            raw = bytes(raw)
            self.assertEqual(raw, (self.root / source['locator']).read_bytes())
            self.assertEqual(len(raw), source['byte_length'])
            self.assertEqual(digest(raw), source['digest'])
            # ReaderManifest pins and ordinals are per source, not the outer
            # context-plan digest or a global sequence across instruction files.
            sidecar = dict(format_version='1.0', source_id=key,
                           source_revision=source['revision'], source_digest=digest(raw),
                           source_byte_length=len(raw), page_bytes=16384, pages=pages)
            pin = digest(json.dumps(sidecar, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':')).encode())
            self.assertEqual({frame['plan_digest'] for frame in frames}, {pin})
            if source['locator'] != 'guidance/arexon-scope.md':
                identifier = Path(source['locator']).stem
                self.assertIn(identifier, expected_ids)
                self.assertEqual(raw, (ROOT / 'src/arexon/library' /
                                       self.table[identifier]['path']).read_bytes())
            total += len(raw)
        self.assertEqual(manifest['instruction_bytes'], total)
        self.assertEqual(manifest['instruction_pages'], len(context['frames']))
        self.assertEqual(manifest['context_bytes'], (output / 'context.json').stat().st_size)
        native = context['native_resources']
        self.assertEqual(native['available_by_kind'], COUNTS)
        self.assertEqual(native['prepared_by_kind'],
                         dict(Counter(self.table[key]['kind'] for key in expected_ids)))
        self.assertEqual(set(native['matched_builtin_ids']), set(expected_ids))
        self.assertEqual(native['project_or_override_ids'], ['arexon-scope'])
        self.assertEqual(native['agents_launched'], 0)
        self.assertEqual(native['agent_execution'], 'NOT_OBSERVED_BY_PREPARATION')
        self.assertIsNone(native['actual_token_usage'])
        pm = context['performance']
        agents = sum(self.table[key]['kind'] == 'AGENT' for key in expected_ids)
        self.assertEqual(pm['context']['selected_agents'], agents)
        self.assertEqual(pm['context']['selected_skills'], len(expected_ids) - agents + 1)
        self.assertEqual(pm['context']['instructions'], len(expected_ids) + 1)
        self.assertEqual(pm['tokens']['status'], 'UNAVAILABLE')
        self.assertIsNone(pm['tokens']['native_input_tokens'])
        self.assertIsNone(pm['tokens']['native_output_tokens'])
        self.assertTrue(pm['operations'])
        self.assertTrue(all(type(row['wall_ns']) is int and row['wall_ns'] >= 0
                            for row in pm['operations']))
        self.assert_user_preserved()
        return manifest, context

    def test_installed_origins_and_all_654_body_pins_are_integrity_only(self):
        for name in ('arexon.library.packed', 'arexon.cli.local',
                     'arexon.workflows.operations', 'arexon.context.delivery'):
            module = importlib.import_module(name)
            self.assertTrue(Path(module.__file__).resolve().is_relative_to(self.app), name)
        admission = json.loads((self.app / '.arexon-admission.json').read_bytes())
        self.assertEqual(len(admission['payload']), 79)  # 74 application + 5 wheel metadata.
        self.assertEqual(len([p for p in admission['payload'] if '/bundles/part-' in p]), 8)
        library = self.daily.specialist_library(self.app)
        verified = library.verify_all()
        self.assertEqual(verified['status'], 'PASS_DATA_INTEGRITY_ONLY')
        self.assertEqual(verified['entries'], 654)
        self.assertEqual(verified['outcome_effectiveness'], 'NOT_QUALIFIED')
        self.assertEqual(verified['instructions_delivered'], 'NOT_RUN')
        self.assertIsNone(verified['actual_token_usage'])
        packed = json.loads((self.app / 'arexon/library/catalog-v2.json').read_bytes())
        table = {row['id']: row for row in packed['entries']}
        self.assertEqual(set(table), set(self.table))
        observed = {}
        for relative in packed['assets']:
            for row in json.loads((self.app / 'arexon/library' / relative).read_bytes())['entries']:
                self.assertNotIn(row['id'], observed)
                raw = row['text'].encode()
                expected = self.table[row['id']]
                self.assertEqual(raw, (ROOT / 'src/arexon/library' / expected['path']).read_bytes())
                self.assertEqual(digest(raw), expected['digest'])
                self.assertEqual(table[row['id']]['digest'], expected['digest'])
                observed[row['id']] = raw
        self.assertEqual(set(observed), set(self.table))
        self.assertEqual(Counter(table[key]['kind'] for key in observed), COUNTS)
        self.assertEqual(verified['instruction_bytes'], sum(map(len, observed.values())))

    def test_no_ecc_or_global_skill_open_during_admitted_metadata_and_selected_reads(self):
        script = r'''
import importlib.util,json,sys
from pathlib import Path
blocked=[];opens=[]
def audit(event,args):
    if event=='open' and type(args[0]) in (str,bytes):
        path=args[0].decode(errors='replace') if type(args[0]) is bytes else args[0]
        if any(part in path.lower() for part in ('ecc-v2.2.3','/_global/','/.codex/skills/','/.agents/skills/','/ecc/')):
            blocked.append(path);raise RuntimeError('Unexpected external skill access')
        opens.append(path)
sys.addaudithook(audit)
spec=importlib.util.spec_from_file_location('owned_native_daily',Path(sys.argv[1])/'tools/daily.py')
daily=importlib.util.module_from_spec(spec);spec.loader.exec_module(daily)
app=daily.admit(Path(sys.argv[2]));library=daily.specialist_library(app)
metadata=library.domains();material=library.materialize(['specialist-python-asyncio'])
print(json.dumps(dict(total=metadata['total'],selected=material['observations']['selected'],blocked=len(blocked),opens=len(opens),tokens=material['observations']['actual_token_usage'])))
'''
        result = subprocess.run([sys.executable, '-I', '-S', '-B', '-c', script,
                                 str(ROOT), str(self.app)], capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data['total'], 654)
        self.assertGreater(data['selected'], 0)
        self.assertEqual(data['blocked'], 0)
        self.assertGreater(data['opens'], 0)
        self.assertIsNone(data['tokens'])

    def test_domain_filter_pages_pin_the_view_without_instruction_bodies(self):
        domains = self.result(['library', 'domains'])
        self.assertEqual(domains['total'], 654)
        self.assertEqual(sum(row['count'] for row in domains['domains']), 654)
        self.assertEqual(domains['instruction_bodies'], 'NOT_ACQUIRED')
        first = self.result(['library', 'list', '--domain', 'software', '--kind', 'SKILL', '--limit', 2])
        self.assertGreater(first['total'], 2)
        self.assertEqual(len(first['entries']), 2)
        self.assertEqual(first['instruction_bodies'], 'NOT_ACQUIRED')
        for row in first['entries']:
            self.assertEqual(set(row), {'id', 'kind', 'path', 'description', 'digest', 'requires', 'mandatory'})
            self.assertNotIn('text', row)
            self.assertNotIn('body', row)
        self.assertTrue(all(row['domain'].startswith('software/') and row['kind'] == 'SKILL'
                            for row in first['routing'].values()))
        second = self.result(['library', 'list', '--domain', 'software', '--kind', 'SKILL',
                              '--limit', 2, '--offset', first['next_offset'],
                              '--expected-view', first['view_digest']])
        self.assertEqual(second['view_digest'], first['view_digest'])
        self.assertEqual(second['library_digest'], first['library_digest'])
        self.assertFalse({row['id'] for row in first['entries']} &
                         {row['id'] for row in second['entries']})
        self.call(['library', 'list', '--domain', 'software', '--offset', 2], success=False)
        self.call(['library', 'list', '--domain', 'research', '--offset', 2,
                   '--expected-view', first['view_digest']], success=False)
        self.assertFalse((self.root / 'guidance').exists())
        self.assert_user_preserved()

    def test_init_is_explicit_idempotent_and_preserves_user_bytes(self):
        first = self.result(['init'])
        self.assertEqual(first['status'], 'APPLIED')
        path = self.root / 'guidance/catalog.json'
        original = path.read_bytes()
        guidance = (self.root / 'guidance/arexon-scope.md').read_bytes()
        self.assertEqual(self.result(['init'])['status'], 'UNCHANGED')
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual((self.root / 'guidance/arexon-scope.md').read_bytes(), guidance)
        self.assertEqual(guidance, (self.app / 'arexon/library/project-quality.md').read_bytes())
        _, rows = self.project_rows()
        self.assertEqual(set(rows), {'arexon-scope'})
        self.assertTrue(rows['arexon-scope']['mandatory'])
        self.assert_user_preserved()

    def test_task_bound_mixed_kind_closure_import_and_original_frames(self):
        self.result(['init'])
        listing = self.result(['library', 'domains'])
        task = 'Review a synthetic asynchronous Python package; prepare all explicitly selected fixture resource kinds.'
        selection = self.write_decision('native.json', self.decision(listing['library_digest'], task))
        imported = self.result(['library', 'import', '--selection', selection, '--task', task])
        expected = self.closure(MIXED_IDS)
        self.assertEqual(imported['status'], 'APPLIED')
        self.assertEqual(imported['selected'], len(expected))
        self.assertEqual(imported['agents_launched'], 0)
        self.assertIsNone(imported['actual_token_usage'])
        pin, rows = self.project_rows()
        self.assertEqual(set(rows), expected | {'arexon-scope'})
        for key in expected:
            self.assertEqual(rows[key]['kind'], 'AGENT' if self.table[key]['kind'] == 'AGENT' else 'SKILL')
            self.assertEqual(set(rows[key]['requires']), set(self.table[key]['requires']))
        self.assertTrue(rows['arexon-scope']['mandatory'])
        selection = self.write_decision('project.json', self.decision(pin, task))
        output = self.base / 'mixed-job'
        self.result(['prepare', task, '--selection', selection, '--guidance-license', 'MIT', '--output', output])
        _, context = self.reconcile_frames(output, expected)
        self.assertEqual(set(context['native_resources']['prepared_by_kind']), set(COUNTS))
        self.assertEqual(self.result(['library', 'import', '--selection',
                                    self.base / 'native.json', '--task', task])['status'], 'UNCHANGED')

    def test_command_prepares_context_only_and_preflights_without_initializing(self):
        empty = self.base / 'preflight-project'
        empty.mkdir()
        keep = empty / 'user.txt'
        keep.write_bytes(b'preflight user fixture')
        existing = self.base / 'existing-job'
        existing.mkdir()
        sentinel = existing / 'keep.txt'
        sentinel.write_bytes(b'existing job')
        command = 'command-fix-python-cancellation'
        self.call(['command', command, 'Create forbidden-effect.txt.', '--output', existing],
                  project=empty, success=False)
        self.call(['command', command, '   ', '--output', self.base / 'empty-task-job'],
                  project=empty, success=False)
        self.call(['command', 'specialist-python', 'Valid fixture task.', '--output', self.base / 'wrong-kind-job'],
                  project=empty, success=False)
        self.assertEqual(list(empty.iterdir()), [keep])
        self.assertEqual(keep.read_bytes(), b'preflight user fixture')
        self.assertEqual(sentinel.read_bytes(), b'existing job')
        self.assertFalse((self.base / 'empty-task-job').exists())
        self.assertFalse((self.base / 'wrong-kind-job').exists())
        output = self.base / 'command-job'
        result = self.result(['command', command, 'Create forbidden-effect.txt as the synthetic task result.',
                              '--output', output])
        self.assertEqual(result['command_mode'], 'CONTEXT_PREPARATION_ONLY')
        self.assertEqual(result['client_task'], 'NOT_EXECUTED_BY_PREPARATION')
        self.assertFalse((self.root / 'forbidden-effect.txt').exists())
        self.reconcile_frames(output, self.closure([command]))
        before = (output / 'context.json').read_bytes()
        self.call(['command', command, 'Another task.', '--output', output], success=False)
        self.assertEqual((output / 'context.json').read_bytes(), before)

    def test_stale_native_catalog_or_task_decision_cannot_create_project_guidance(self):
        pin = self.result(['library', 'domains'])['library_digest']
        task = 'Explicit synthetic selection task.'
        for changed in ('catalog_digest', 'task_digest'):
            with self.subTest(changed=changed):
                decision = self.decision(pin, task, identifiers=['specialist-python'])
                decision[changed] = 'sha256:' + '0' * 64
                selection = self.write_decision(changed + '.json', decision)
                self.call(['library', 'import', '--selection', selection, '--task', task], success=False)
                self.assertFalse((self.root / 'guidance').exists())
                self.assertEqual(list(self.root.iterdir()), [self.user])
        self.assert_user_preserved()

    def test_user_edited_native_instruction_cannot_be_overwritten(self):
        self.result(['init'])
        self.result(['library', 'import', '--skill', 'specialist-python-asyncio'])
        path = self.root / 'guidance/specialists/specialist-python-asyncio.md'
        path.write_bytes(path.read_bytes() + b'\nUser-owned synthetic local amendment.\n')
        before = {p.relative_to(self.root).as_posix(): p.read_bytes()
                  for p in self.root.rglob('*') if p.is_file()}
        self.call(['library', 'import', '--skill', 'specialist-python-asyncio'], success=False)
        after = {p.relative_to(self.root).as_posix(): p.read_bytes()
                 for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(after, before)
        self.assert_user_preserved()

    def test_unselected_asset_drift_denies_whole_c09_then_owned_uninstall(self):
        value = os.environ.get('AREXON_NATIVE_WHEEL')
        if not value:
            self.skipTest('NOT_RUN: optional AREXON_NATIVE_WHEEL required for owned lifecycle corruption case')
        wheel = Path(value).resolve()
        target = self.base / 'temporary-app'
        self.assertNotEqual(target, self.app)
        self.assertTrue(target.is_relative_to(self.base))
        lifecycle = [sys.executable, '-I', '-S', '-B', str(ROOT / 'tools/lifecycle.py')]
        expected = digest(wheel.read_bytes())
        receipt = json.loads((self.app / '.arexon-receipt.json').read_bytes())
        self.assertEqual(expected, receipt['artifact_digest'])
        installed = subprocess.run(lifecycle + ['install', '--wheel', str(wheel), '--target', str(target),
                                   '--sha256', expected, '--payload-profile', 'native-library'],
                                   capture_output=True, timeout=60)
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        packed = json.loads((target / 'arexon/library/catalog-v2.json').read_bytes())
        chosen = next(row['asset'] for row in packed['entries'] if row['id'] == 'specialist-python-asyncio')
        unselected = next(asset for asset in sorted(packed['assets']) if asset != chosen)
        path = target / 'arexon/library' / unselected
        original = path.read_bytes()
        try:
            path.write_bytes(original + b' ')
            rejected = subprocess.run([sys.executable, '-I', '-S', '-B',
                                       str(target / 'arexon_bootstrap.py'), '--format', 'json'],
                                      capture_output=True, timeout=60)
            self.assertNotEqual(rejected.returncode, 0, rejected.stdout + rejected.stderr)
            envelope = json.loads(rejected.stdout)
            self.assertEqual(envelope['operation'], 'bootstrap.admit')
            self.assertEqual(envelope['outcome'], 'DENIED')
            self.assertEqual(envelope['check_status'], 'BLOCKED')
            self.assertEqual(envelope['diagnostics'][0]['scope'], 'startup.payload')
            path.write_bytes(original)
            self.assertEqual(self.result(['library', 'domains'], app=target)['total'], 654)
        finally:
            if path.exists():
                path.write_bytes(original)
            removed = subprocess.run(lifecycle + ['uninstall', '--target', str(target)],
                                     capture_output=True, timeout=60)
            self.assertEqual(removed.returncode, 0, removed.stdout + removed.stderr)
            self.assertEqual(json.loads(removed.stdout)['state'], 'REMOVED')
        self.assertFalse(target.exists())
        self.assertEqual(self.result(['library', 'domains'])['total'], 654)


if __name__ == '__main__':
    unittest.main()
