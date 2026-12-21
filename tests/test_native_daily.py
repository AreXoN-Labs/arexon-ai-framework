"""SOURCE adapter integration; C09-installed qualification is a separate suite."""
import importlib.util
import json
import hashlib
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('native_source_daily',ROOT/'tools/daily.py')
daily=importlib.util.module_from_spec(spec);spec.loader.exec_module(daily)


class NativeSourceHelpers(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve();self.app=ROOT/'src'

    def test_explicit_init_preserves_user_files_and_second_init_is_unchanged(self):
        keep=self.root/'user.txt';keep.write_bytes(b'preserve')
        self.assertEqual(daily.init_guidance(self.app,self.root)['status'],'APPLIED')
        before=(self.root/'guidance/catalog.json').read_bytes()
        self.assertEqual(daily.init_guidance(self.app,self.root)['status'],'UNCHANGED')
        self.assertEqual((self.root/'guidance/catalog.json').read_bytes(),before)
        self.assertEqual(keep.read_bytes(),b'preserve')
        rows=daily.project_catalog(self.root).rows()
        self.assertEqual(len(rows),1);self.assertTrue(rows[0]['mandatory'])

    def test_explicit_builtin_role_materialization_preserves_project_constraints(self):
        daily.init_guidance(self.app,self.root)
        result=daily.import_specialists(self.app,self.root,['agent-python-engineer'])
        self.assertEqual(result['status'],'APPLIED')
        rows={row['id']:row for row in daily.project_catalog(self.root).rows()}
        self.assertEqual(rows['agent-python-engineer']['kind'],'AGENT')
        self.assertTrue(rows['arexon-scope']['mandatory'])
        self.assertTrue(all(rows[key]['kind']=='SKILL' for key in rows['agent-python-engineer']['requires']))
        self.assertEqual(daily.import_specialists(self.app,self.root,['agent-python-engineer'])['status'],'UNCHANGED')

    def test_init_and_import_cannot_write_through_linked_project_guidance(self):
        with tempfile.TemporaryDirectory() as temp:
            outside=Path(temp).resolve()
            (self.root/'guidance').symlink_to(outside,target_is_directory=True)
            with self.assertRaises(ValueError):daily.init_guidance(self.app,self.root)
            self.assertEqual(list(outside.iterdir()),[])

    def test_native_auto_reuses_current_model_and_exposes_only_bootstrap_instructions(self):
        result=daily.auto_handoff(self.root,'Verify the native bundled library using the qualified local entry.',native=True)
        self.assertEqual(result['provider_api_calls'],0)
        self.assertEqual(result['model'],'INHERIT_CURRENT')
        self.assertEqual(result['mode'],'ADAPTIVE_LOCAL_SUPPORT')
        self.assertIn(' support --format text once',result['prompt'])
        self.assertNotIn('library import',result['prompt'])
        self.assertLessEqual(len(result['prompt'].encode()),1000)

    def test_native_library_facade_uses_fixed_local_data_and_no_source_tree_body_lookup(self):
        library=daily.specialist_library(self.app)
        self.assertGreaterEqual(library.domains()['total'],340)
        library.materialize(['specialist-python'])
        self.assertGreater(library.statistics()['asset_reads'],0)
        self.assertEqual(library.describe('specialist-python')['entry']['origin'],'ORIGINAL')

    def test_support_uses_existing_mandatory_bodies_without_project_writes(self):
        support = daily.load('test_daily_support', ROOT/'tools/task_support.py')
        task = 'Correct a typo in the API reference without changing behavior.'
        expected = daily.rule_selection(self.app, self.root, task, paths=['api.py'],
                                        recommendations=0)
        context = support.prepare(self.app, self.root, task, ['api.py'], [], [], None,
                                  load_library=daily.specialist_library,
                                  select_rules=daily.rule_selection)
        self.assertEqual(context['mode'], 'LIGHT')
        self.assertEqual(context['optional_skill_roots'], [])
        self.assertEqual([frame['id'] for frame in context['instructions']],
                         expected['delivery_ids'])
        for frame in context['instructions']:
            self.assertEqual(frame['sha256'],
                             'sha256:'+hashlib.sha256(frame['body'].encode()).hexdigest())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_support_escalates_scope_and_avoids_generic_specialists(self):
        support = daily.load('test_daily_support', ROOT/'tools/task_support.py')
        self.assertEqual(support.route('Read-only review of a production incident', []), 'DEEP')
        self.assertEqual(support.route('Fix the date parser and test boundary inputs', []), 'SMART')
        self.assertEqual(support.route('Diagnose data corruption without changing behavior', []), 'SMART')
        self.assertEqual(support.route('Refactor the event adapter across services',
                                       [f'service-{i}/core.py' for i in range(5)]), 'DEEP')
        self.assertEqual(support.route('Correct a typo', [], minimum='DEEP'), 'DEEP')
        library = daily.specialist_library(self.app)
        self.assertEqual(support.shortlist(library, 'Fix the function and add a test', 'SMART'), [])
        self.assertIn('specialist-sqlite-wal-contention',
                      support.shortlist(library, 'Investigate SQLite WAL contention', 'SMART'))

    def test_bounded_repair_preserves_specialist_support_and_scope_escalation(self):
        support = daily.load('test_bounded_routing', ROOT/'tools/task_support.py')
        task = 'Correct the function so it returns the first matching item for a duplicate key.'
        self.assertEqual(support.route(task, ['lookup.py']), 'LIGHT')
        self.assertEqual(support.route(task, ['lookup.py', 'interface.py']), 'SMART')
        self.assertEqual(support.route(task, ['auth/session.py']), 'SMART')
        self.assertEqual(support.route(task, ['lookup.py'], minimum='SMART'), 'SMART')
        self.assertEqual(support.route('Review the production migration.', ['store.py']), 'DEEP')
        self.assertEqual(support.route(task+' Do not run a security audit.', ['lookup.py']), 'LIGHT')
        self.assertEqual(support.route(task+' Do not run a security audit. Then review the production migration.',
                                       ['lookup.py']), 'DEEP')
        self.assertEqual(support.route(task+' Do not run a security audit.', ['auth/session.py']), 'SMART')
        self.assertEqual(support.route('Fix the function to return an empty result without changing authorization.',
                                       ['lookup.py']), 'SMART')
        self.assertEqual(support.route('Fix the function to return no duplicate records from the production database.',
                                       ['lookup.py']), 'SMART')
        self.assertEqual(support.route('Fix a duplicate result without changes to the production migration.',
                                       ['lookup.py']), 'DEEP')
        # A specific existing specialist match survives the new LIGHT heuristic.
        from unittest.mock import patch
        with patch.object(support, 'shortlist', return_value=['specialist-python']) as shortlist:
            context, _ = daily.startup_support(support, self.app, self.root, task, sources=['lookup.py'],
                technologies=[], custom_rules=[], minimum=None, without_optional=False)
        self.assertEqual(shortlist.call_args.args[2], 'SMART')
        self.assertEqual(context['mode'], 'SMART')
        self.assertEqual(context['optional_skill_roots'], ['specialist-python'])

    def test_compact_mcp_rule_sections_preserve_operational_and_explicit_text(self):
        support = daily.load('test_compact_rule_sections', ROOT/'tools/task_support.py')
        task = 'Correct the function so it returns the first matching item for a duplicate key.'
        owner = '# Owner-specific instructions\n\nKeep the existing tie-break order.\n'
        (self.root/'owner.md').write_text(owner)
        options = dict(sources=['lookup.py'], technologies=[], custom_rules=[], minimum=None,
                       without_optional=False, explicit_paths=['owner.md'])
        context, compact = daily.startup_support(support, self.app, self.root, task, **options, compact_rules=True)
        exact, full = daily.startup_support(support, self.app, self.root, task, **options, with_receipt=True,
                                           compact_rules=True)
        self.assertEqual(context['instructions'], exact['instructions'])
        self.assertEqual(support.verify_received_packet(exact, full)['status'], 'RECEIVED_VERIFIED')
        self.assertIn(owner, compact)
        self.assertLess(len(compact.encode()), len(full.encode()))
        scope = 'Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.'
        self.assertEqual(compact.count(scope), 1)
        self.assertEqual(compact.count('Application and practical effectiveness require separate task evidence.'), 1)
        bundled = [frame for frame in context['instructions'] if frame['id'].startswith('rule-')]
        self.assertTrue(bundled)
        for frame in bundled:
            original = frame['body'].split('\n---\n\n', 1)[1].split('\n\n## Provenance', 1)[0]
            self.assertIn(original.replace(' '+scope, '', 1), compact)
            self.assertIn('['+frame['id']+']', compact)
        # An unknown document structure is delivered whole rather than guessed at.
        altered = dict(context, instructions=[dict(bundled[0], body=bundled[0]['body']+'Unrecognized footer.\n')])
        self.assertIn(altered['instructions'][0]['body'], support.render(altered))
        altered['instructions'][0]['body'] = bundled[0]['body'].replace('description: "', 'description: "Additional scope. ', 1)
        self.assertIn(altered['instructions'][0]['body'], support.render(altered))

    def test_ambiguous_skill_scores_abstain_without_losing_mandatory_rules(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        support = daily.load('test_support_ambiguity', ROOT/'tools/task_support.py')
        library = daily.specialist_library(self.app)
        candidates = [
            dict(id='specialist-sqlite-lock-reader', kind='SKILL', description='SQLite lock recovery'),
            dict(id='specialist-sqlite-lock-writer', kind='SKILL', description='SQLite lock recovery'),
        ]
        self.assertEqual([], support.shortlist(SimpleNamespace(_table={r['id']:r for r in candidates}),
                                               'Investigate SQLite lock recovery', 'SMART'))
        with patch.object(support, 'shortlist', return_value=[]):
            result, body = daily.startup_support(support, self.app, self.root,
                'Investigate SQLite lock recovery.', sources=['example.py'],
                technologies=[], custom_rules=[], minimum=None, without_optional=False, with_receipt=True)
        proof = support.delivery_receipt(result)
        self.assertTrue(proof['mandatory_aliases'])
        self.assertTrue(body.endswith('End of AreXoN guidance.'))
        self.assertEqual(result['optional_skill_roots'], [])
        self.assertEqual(library.verify_all()['entries'], 840)

    def test_auto_pins_selected_installation_and_retains_legacy_packed_handoff(self):
        explicit = daily.auto_handoff(self.root, 'Review project guidance.', native=True, app=self.app,
                                      sources=['nested/a b.py'], technologies=['node'],
                                      custom_rules=['guidance/project-rules.json'])
        import shlex
        self.assertIn('--app '+shlex.quote(str(self.app))+' support', explicit['prompt'])
        self.assertIn("--source 'nested/a b.py' --technology node --custom-rules", explicit['prompt'])
        old = daily.auto_handoff(self.root, 'Review project guidance.', native=True, app=self.root)
        self.assertEqual(old['mode'], 'HOST_MODEL_CATALOG_SELECTION')
        self.assertIn('library import --selection FILE --task TASK', old['prompt'])

    def test_delivery_receipt_checks_real_prepared_packet_and_rejects_changed_bodies(self):
        import hashlib
        support=daily.load('test_delivery_receipt',ROOT/'tools/task_support.py')
        context,body=daily.startup_support(support,self.app,self.root,'Review the README read-only.',
            sources=['README.md'],technologies=[],custom_rules=[],minimum=None,without_optional=True,with_receipt=True)
        proof=support.delivery_receipt(context)
        self.assertEqual(proof['packet_sha256'],'sha256:'+hashlib.sha256(body.encode()).hexdigest())
        self.assertEqual(proof['client_delivery'],'NOT_OBSERVED')
        self.assertTrue(proof['mandatory_aliases'])
        self.assertNotIn('body',proof['instructions'][0])
        from copy import deepcopy
        for change in ('missing', 'truncated', 'reordered'):
            changed = deepcopy(context)
            if change == 'missing':
                changed['instructions'].pop()
            elif change == 'truncated':
                changed['instructions'][0]['body'] = changed['instructions'][0]['body'][:-1]
            else:
                changed['instructions'][:2] = reversed(changed['instructions'][:2])
            with self.subTest(change=change), self.assertRaises(support.CompactDeliveryError):
                support.delivery_receipt(changed)

    def test_observed_packet_verification_requires_exact_received_text(self):
        support=daily.load('test_received_receipt',ROOT/'tools/task_support.py')
        context,body=daily.startup_support(support,self.app,self.root,'Review the README read-only.',
            sources=['README.md'],technologies=[],custom_rules=[],minimum=None,without_optional=True,with_receipt=True)
        proof=support.verify_received_packet(context, body)
        self.assertEqual(proof['status'], 'RECEIVED_VERIFIED')
        self.assertEqual(proof['client_delivery'], 'EXACT_RECEIVED_TEXT')
        self.assertEqual(proof['model_consumption'], 'NOT_OBSERVED')
        for received in ('', body[:-1], body.replace('End of AreXoN guidance.', 'Different frame.'), body+'\n'):
            with self.subTest(length=len(received)), self.assertRaises(support.CompactDeliveryError):
                support.verify_received_packet(context, received)

    def test_generic_prompt_needs_no_optional_metadata_scan(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        support=daily.load('test_support_generic',ROOT/'tools/task_support.py')
        table=Mock()
        self.assertEqual(support.shortlist(SimpleNamespace(_table=table), 'Check code.', 'SMART'), [])
        table.values.assert_not_called()

    def test_deep_keeps_required_packet_when_advisory_guidance_overflows(self):
        support = daily.load('test_daily_support_limit', ROOT/'tools/task_support.py')
        task = 'Review the PostgreSQL schema migration'
        calls = []

        def select(*args, recommendations, **kwargs):
            calls.append(recommendations)
            body = 'a' * 14001 if recommendations else 'complete required body'
            return {'instruction_frames': [{'id': 'required', 'body': body}]}

        result = support.prepare(self.app, self.root, task, ['schema.sql'], [], [], None,
                                 load_library=daily.specialist_library, select_rules=select,
                                 expanded=True)
        self.assertEqual(calls, [2, 0])
        self.assertEqual(result['mode'], 'DEEP')
        self.assertEqual(result['instructions'], [{'id':'required','body':'complete required body'}])

        def too_large(*args, **kwargs):
            return {'instruction_frames': [{'id': 'required', 'body': 'a' * 14001}]}

        with self.assertRaises(support.CompactDeliveryError):
            support.prepare(self.app, self.root, task, [], [], [], None,
                            load_library=daily.specialist_library, select_rules=too_large)


    def test_native_launch_receives_task_and_required_bodies_once(self):
        from unittest.mock import patch

        task = 'Fix the SQLite WAL contention during writes.'
        required = daily.rule_selection(self.app, self.root, task, paths=['app.py'], recommendations=0,
                                        include_bodies=True)['instruction_frames']
        args = ['arexon', '--app', str(self.app), '--project-root', str(self.root),
                'codex', '--source', 'app.py', '--without-optional', '--', task]
        def inspect_launch(argv, *, cwd):
            self.assertEqual(argv[:2], ['codex', '--'])
            self.assertEqual(cwd, self.root)
            self.assertNotIn(task, argv[2])
            filename, _ = json.JSONDecoder().raw_decode(argv[2].removeprefix('Read '))
            packet = Path(filename)
            self.assertEqual(packet.parent.stat().st_mode & 0o777, 0o700)
            body = packet.read_text()
            self.assertEqual(body.count(task), 1)
            for frame in required:
                self.assertEqual(body.count(frame['body']), 1)
            self.assertNotIn('SQLite WAL contention troubleshooting', body)
            return 0

        with patch.object(daily.sys, 'argv', args), patch.object(daily, 'admit', return_value=self.app):
            with patch.object(daily.subprocess, 'call', side_effect=inspect_launch) as launch:
                self.assertEqual(daily.main(), 0)
        launch.assert_called_once()
        self.assertEqual(list(self.root.iterdir()), [])

    def test_unspecified_paths_defer_and_short_auto_keeps_its_contract(self):
        import contextlib
        import io
        from unittest.mock import patch

        task = 'Fix the query.'
        args = ['arexon', '--app', str(self.app), '--project-root', str(self.root)]
        options = ['--minimum', 'SMART', '--without-optional', '--', task]
        with patch.object(daily, 'admit', return_value=self.app):
            with patch.object(daily.sys, 'argv', args + ['codex'] + options):
                with patch.object(daily.subprocess, 'call', return_value=0) as launch:
                    self.assertEqual(daily.main(), 0)
                    self.assertEqual(launch.call_args.args[0][:2], ['codex', '--'])
                    native_prompt = launch.call_args.args[0][2]
            with patch.object(daily.sys, 'argv', args + ['auto'] + options):
                with contextlib.redirect_stdout(io.StringIO()) as capture:
                    self.assertEqual(daily.main(), 0)
        exported = json.loads(capture.getvalue())['prompt']
        self.assertEqual(exported, native_prompt)
        self.assertLessEqual(len(exported.encode()), 1000)
        self.assertIn('support --minimum SMART --without-optional --format text', exported)
        self.assertIn('Read all bodies and the final line End of AreXoN guidance', exported)
        self.assertIn('Use explicit preparation if output is incomplete', exported)
        self.assertIn('Add any known --source paths', exported)

    def test_lite_deep_delivers_mandatory_guidance_without_automatic_advisory_work(self):
        support = daily.load('test_lite_support', ROOT/'tools/task_support.py')
        task = 'Review the schema migration for SQLite WAL contention.'
        paths = ['schema.sql', 'migration.py']
        base = daily.rule_selection(self.app, self.root, task, paths=paths, recommendations=0,
                                    include_bodies=True)['instruction_frames']
        from unittest.mock import patch
        with patch.object(daily, 'rule_selection', wraps=daily.rule_selection) as selection:
            result, body = daily.startup_support(support, self.app, self.root, task, sources=paths,
                    technologies=[], custom_rules=[], minimum=None, without_optional=False)
        selection.assert_called_once()
        self.assertEqual(selection.call_args.kwargs['recommendations'], 0)
        self.assertEqual(result['mode'], 'DEEP')
        self.assertLessEqual(len(result['optional_skill_roots']), 1)
        self.assertTrue({frame['sha256'] for frame in base} <=
                        {frame['sha256'] for frame in result['instructions']})
        self.assertTrue(body.endswith('End of AreXoN guidance.'))

    def test_expanded_scope_is_forwarded_to_deferred_support(self):
        result = daily.auto_handoff(self.root, 'Review the schema migration.', native=True,
                                    app=self.app, expanded=True, minimum='DEEP')
        self.assertIn('support --minimum DEEP --expanded --format text once', result['prompt'])

    def test_connection_library_reuses_only_exact_manifest_and_rechecks_selected_pack(self):
        from unittest.mock import patch
        load = daily.support_library_loader(self.app)
        first = load(self.app)
        key = 'specialist-python'
        asset = 'arexon/library/' + first._table[key]['asset']
        initial = first.selected_body_reader()(key)
        self.assertIs(load(self.app), first)
        read_actual = daily.read_project_bytes

        def replace(path):
            def read(root, name, maximum):
                raw = read_actual(root, name, maximum)
                return raw + b' invalid' if name == path else raw
            return read

        with patch.object(daily, 'read_project_bytes', side_effect=replace(asset)):
            self.assertIs(load(self.app), first)
            with self.assertRaises(ValueError):
                first.selected_body_reader()(key)
        with patch.object(daily, 'read_project_bytes', side_effect=replace('arexon/library/catalog-v2.json')):
            with self.assertRaises(ValueError):
                load(self.app)
        self.assertIs(load(self.app), first)
        self.assertEqual(first.selected_body_reader()(key), initial)

    def test_startup_snapshot_rereads_packs_only_for_new_requests(self):
        from collections import Counter
        from unittest.mock import patch

        support = daily.load('test_startup_snapshot', ROOT/'tools/task_support.py')
        with patch.object(daily, 'read_project_bytes', wraps=daily.read_project_bytes) as read:
            def startup():
                return daily.startup_support(support, self.app, self.root,
                    'Write a small Python function.', sources=['app.py'],
                    technologies=[], custom_rules=[], minimum=None, without_optional=False)

            first = startup()
            reads = Counter(call.args[1] for call in read.call_args_list if '/bundles/' in call.args[1])
            self.assertTrue(reads)
            self.assertEqual(set(reads.values()), {1})
            second = startup()
            twice = Counter(call.args[1] for call in read.call_args_list if '/bundles/' in call.args[1])
            self.assertEqual(twice, reads + reads)
        self.assertEqual(first, second)


if __name__=='__main__':unittest.main()
