"""Real owned FILE/restart tests; no native-client, model or power-loss claim."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile
import unittest
from unittest.mock import patch

from arexon.context.workspace_memory import WorkspaceMemory
from arexon.contracts.validation import ContractError, identity
from arexon.workflows.operations import OwnedChanges


def project(root):
    key = hashlib.sha256(str(root).encode()).hexdigest()
    return dict(record_type='Project', schema_version='1.0', record_id='prj-' + key[:32],
        project_id='prj-' + key[:32], revision=1, created_at='2026-12-14T00:00:00.000000Z',
        name='Owned memory fixture', root_id='root-' + key[:32],
        origin_instance_id='instance-' + key[:32], state_schema=1, default_profile='BALANCED')


class WorkspaceMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='arexon-memory-', dir='/private/tmp')
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.root = self.base / 'project'; self.root.mkdir()
        self.state = self.root / 'memory-state'; self.state.mkdir(mode=0o700)
        (self.root / 'code.py').write_bytes(b'VALUE = 1\n')
        (self.root / 'notes.md').write_bytes(b'Owned recovery notes.\n')
        self.project = project(self.root)
        self.scope = identity(dict(project=self.project['project_id'], purpose='explicit-facts'))
        self.options = dict(owner='project-memory', permission_scope=self.scope,
            source_paths=['code.py', 'notes.md'], actor='host:fixture',
            policy_digest=identity('existing-policy'), config_digest=identity('existing-config'))

    def open(self, **overrides):
        return WorkspaceMemory.open(self.project, self.root, self.state, **(self.options | overrides))

    def remember(self, memory, key='fact', text='The module exposes VALUE.', **options):
        return memory.remember(key, text, paths=['code.py'], confidence=90, **options)

    def assert_code(self, code, callback):
        with self.assertRaises(ContractError) as caught:
            callback()
        self.assertEqual(caught.exception.code, code)

    def test_explicit_facts_survive_restart_with_independently_reacquired_file_pins(self):
        memory = self.open()
        self.assertFalse((self.state / 'memory.json').exists())
        self.remember(memory)
        first = memory.save()
        self.assertEqual(first['status'], 'SAVED'); self.assertEqual(first['generation'], 1)
        fresh = self.open()
        result = fresh.search('module VALUE')
        self.assertEqual([row['entry_id'] for row in result['entries']], ['fact'])
        pin = result['entries'][0]['sources'][0]
        self.assertEqual(pin['digest'], 'sha256:' + hashlib.sha256((self.root / 'code.py').read_bytes()).hexdigest())
        self.assertEqual(result['source_observation'], 'REACQUIRED_FILE_BYTES_SAME_HANDLE')
        self.assertFalse(result['grants_restored']); self.assertIsNone(result['native_token_usage'])
        self.assertEqual(stat.S_IMODE((self.state / 'memory.json').stat().st_mode), 0o600)

    def test_changed_source_invalidates_transitive_descendants_but_retains_unrelated_fact(self):
        memory = self.open(); self.remember(memory, 'base', 'Base code fact')
        memory.remember('derived', 'Derived code explanation', paths=['notes.md'], parents=['base'])
        memory.remember('safe', 'Independent recovery note', paths=['notes.md']); memory.save()
        (self.root / 'code.py').write_bytes(b'VALUE = 2\n')
        fresh = self.open()
        observed = fresh.search('code')
        self.assertEqual(observed['entries'], [])
        self.assertEqual(observed['invalidated_entry_ids'], ['base', 'derived'])
        self.assertEqual([x['entry_id'] for x in fresh.search('recovery')['entries']], ['safe'])
        fresh.save()
        self.assertEqual([x['entry_id'] for x in self.open().search('recovery')['entries']], ['safe'])

    def test_refresh_needs_source_metadata_without_serializing_fact_text(self):
        from arexon.context.memory import ProjectMemory

        memory = self.open()
        self.remember(memory, 'stale', 'Code fact')
        memory.remember('current', 'Independent recovery note', paths=['notes.md'])
        memory.save()
        (self.root / 'code.py').write_bytes(b'VALUE = 2\n')

        with patch.object(ProjectMemory, 'snapshot', side_effect=AssertionError('Serialized full fact text')):
            self.assertEqual(memory.refresh(), ['stale'])
            self.assertEqual([row['entry_id'] for row in memory.search('recovery')['entries']], ['current'])
        self.assertEqual(memory.save()['status'], 'SAVED')

    def test_batch_reads_shared_source_once_before_publication_and_rechecks_at_save(self):
        from arexon.context import workspace_memory
        memory = self.open()
        facts = [
            dict(id='first', text='First current code fact.', sources=['code.py']),
            dict(id='second', text='Second current code fact.', sources=['code.py']),
            dict(id='recovery', text='Recovery uses the notes.', sources=['notes.md']),
        ]
        with patch.object(workspace_memory, '_read', wraps=workspace_memory._read) as observed:
            memory.remember_many(facts)
        self.assertCountEqual([row.args[1] for row in observed.call_args_list], [['code.py'], ['notes.md']])
        (self.root / 'code.py').write_bytes(b'VALUE = 2\n')
        receipt = memory.save()
        self.assertEqual(receipt['invalidated_entry_ids'], ['first', 'second'])
        reopened = WorkspaceMemory(self.project, self.root, self.state, **self.options)
        self.assertEqual([row['entry_id'] for row in reopened.recall_many(
            ['first', 'second', 'recovery'])['entries']], ['recovery'])

    def test_batch_can_replace_a_source_before_adding_another_at_the_byte_ceiling(self):
        for name in ('code.py', 'notes.md', 'extra.md'):
            (self.root / name).write_bytes(b'123456')
        memory = self.open(source_paths=['code.py', 'notes.md', 'extra.md'])
        self.remember(memory, 'replace')
        memory.save()
        with patch('arexon.context.workspace_memory._SOURCE_LIMIT', 12):
            memory.remember_many([
                dict(id='replace', text='Replacement decision.', sources=['notes.md']),
                dict(id='other', text='Separate decision.', sources=['extra.md']),
            ])
            self.assertEqual(memory.save()['status'], 'SAVED')
        fresh = WorkspaceMemory(self.project, self.root, self.state,
                                **(self.options | {'source_paths': ['code.py', 'notes.md', 'extra.md']}))
        result = fresh.recall_many(['replace','other'])
        self.assertEqual([row['status'] for row in result['results']], ['CURRENT','CURRENT'])
        self.assertEqual(set(result['cited_sources'].values()), {'notes.md','extra.md'})

    def test_failed_byte_ceiling_fallback_restores_the_original_staging(self):
        for name in ('code.py', 'notes.md', 'extra.md'):
            (self.root / name).write_bytes(b'123456')
        memory = self.open(source_paths=['code.py', 'notes.md', 'extra.md'])
        self.remember(memory, 'replace', 'Original decision.')
        memory.save()
        with patch('arexon.context.workspace_memory._SOURCE_LIMIT', 12):
            with self.assertRaises(ContractError):
                memory.remember_many([
                    dict(id='replace', text='Replacement decision.', sources=['notes.md']),
                    dict(id='other', text='', sources=['extra.md']),
                ])
            self.assertEqual(memory.save()['status'], 'UNCHANGED')
        result = memory.recall('replace')
        self.assertEqual([row['text'] for row in result['entries']], ['Original decision.'])
        self.assertEqual(set(result['cited_sources'].values()), {'code.py'})

    def test_invalid_batch_leaves_earlier_facts_unstaged(self):
        memory = self.open()
        facts = [
            dict(id='first', text='Valid individual fact.', sources=['code.py']),
            dict(id='second', text='', sources=['notes.md']),
        ]
        with self.assertRaises(ContractError):
            memory.remember_many(facts)
        self.assertEqual(memory.search('valid')['entries'], [])
        self.assertFalse((self.state / 'memory.json').exists())

    def test_exact_recall_reads_only_relevant_sources_and_never_returns_stale_facts(self):
        memory = self.open()
        self.remember(memory, 'architecture', 'The original driver remains active.')
        memory.remember('operator', 'Keep the earlier operator workflow.', paths=['notes.md'])
        memory.save()
        from arexon.context import workspace_memory
        fresh = WorkspaceMemory(self.project, self.root, self.state, **self.options)
        with patch.object(workspace_memory, '_read', wraps=workspace_memory._read) as observed:
            result = fresh.recall('architecture')
        self.assertEqual([x['entry_id'] for x in result['entries']], ['architecture'])
        self.assertEqual([args.args[1] for args in observed.call_args_list], [['code.py']])
        self.assertEqual(set(result['cited_sources'].values()), {'code.py'})
        self.assertEqual(fresh.recall('unknown')['entries'], [])
        (self.root / 'code.py').write_bytes(b'VALUE = 2\n')
        invalid = fresh.recall('architecture')
        self.assertEqual(invalid['entries'], [])
        self.assertEqual(invalid['invalidated_entry_ids'], ['architecture'])
        self.assertEqual(fresh.recall('operator')['entries'][0]['entry_id'], 'operator')

    def test_batch_reads_shared_lineage_once_and_distinguishes_stale_and_unknown(self):
        (self.root / 'unrelated.md').write_text('Unrelated document.')
        options = self.options | {'source_paths': ['code.py', 'notes.md', 'unrelated.md']}
        writer = self.open(**options)
        self.remember(writer, 'architecture', 'Use the original driver.')
        writer.remember('deployment', 'The operator uses that driver.', paths=['notes.md'], parents=['architecture'])
        writer.remember('operator', 'Keep the earlier operator workflow.', paths=['notes.md'])
        writer.remember('unrelated', 'Independent document.', paths=['unrelated.md'])
        writer.save()
        stored = (self.state / 'memory.json').read_bytes()
        (self.root / 'code.py').write_bytes(b'VALUE = 2\n')
        from arexon.context import workspace_memory
        fresh = WorkspaceMemory(self.project, self.root, self.state, **options)
        with patch.object(workspace_memory, '_read', wraps=workspace_memory._read) as observed:
            result = fresh.recall_many(['deployment', 'operator', 'missing', 'architecture'])
        self.assertCountEqual([c.args[1] for c in observed.call_args_list], [['code.py'], ['notes.md']])
        self.assertEqual([x['entry_id'] for x in result['entries']], ['operator'])
        self.assertEqual([row['status'] for row in result['results']],
                         ['STALE', 'CURRENT', 'NOT_FOUND', 'STALE'])
        issue, = result['results'][0]['affected_source_ids']
        self.assertEqual(result['source_issues'], {issue: {'path': 'code.py', 'status': 'CHANGED'}})
        self.assertEqual((self.state / 'memory.json').read_bytes(), stored)
        with self.assertRaises(ValueError):
            fresh.recall_many(['operator', 'operator'])

        (self.root / 'code.py').rename(self.base / 'withdrawn.py')
        removed = fresh.recall_many(['deployment', 'operator'])
        self.assertEqual([row['status'] for row in removed['results']], ['STALE', 'CURRENT'])
        self.assertEqual(list(removed['source_issues'].values()), [{'path': 'code.py', 'status': 'MISSING'}])

        stale_single = fresh.recall('deployment')
        self.assertEqual(stale_single['invalidated_entry_ids'], ['deployment'])
        self.assertEqual(stale_single['cited_sources'], {})
        self.assertNotIn('source_issues', stale_single)
        self.assertNotIn('results', stale_single)
        loaded = self.open(**options)
        self.assert_code('CONFLICT', lambda: loaded.recall_many(['operator']))

    def test_relevant_search_skips_unrelated_sources_and_fills_stale_matches(self):
        from arexon.context import memory, workspace_memory
        (self.root / 'archive.md').write_bytes(b'Independent archive')
        options = self.options | {'source_paths': ['code.py', 'notes.md', 'archive.md']}
        writer = self.open(**options)
        writer.remember('preferred', 'Deployment decision first', paths=['code.py'])
        writer.remember('fallback', 'Deployment detail', paths=['notes.md'])
        writer.remember('also-safe', 'Deployment note', paths=['notes.md'])
        writer.remember('unused-candidate', 'Deployment sample', paths=['notes.md'])
        writer.remember('unrelated', 'Archive policy', paths=['archive.md'])
        writer.save()
        stored = (self.state / 'memory.json').read_bytes()
        (self.root / 'code.py').write_bytes(b'VALUE = 2\n')
        fresh = WorkspaceMemory(self.project, self.root, self.state, **options)
        copy = memory._copy
        materialized = []

        def watch_copy(value):
            if 'entry_id' in value and 'text' in value:
                materialized.append(value['entry_id'])
            return copy(value)

        with (patch.object(workspace_memory, '_read', wraps=workspace_memory._read) as observed,
              patch.object(memory, '_copy', side_effect=watch_copy)):
            result = fresh.search_relevant('deployment decision', limit=2)
        paths = ['/'.join(call.args[1]) for call in observed.call_args_list]
        self.assertCountEqual(paths, ['code.py','notes.md'])
        self.assertEqual([row['entry_id'] for row in result['entries']], ['also-safe', 'fallback'])
        self.assertEqual(materialized, ['also-safe', 'fallback'])
        self.assertEqual(result['invalidated_entry_ids'], ['preferred'])
        self.assertEqual(result['source_scope'], 'MATCHED_CITATIONS_CHECKED')
        self.assertEqual((self.state / 'memory.json').read_bytes(), stored)
        with patch.object(workspace_memory, '_read', wraps=workspace_memory._read) as observed:
            empty = fresh.search_relevant('no lexical match')
        self.assertEqual(empty['entries'], [])
        observed.assert_not_called()

    def test_relevant_search_rejects_concurrent_fact_withdrawal(self):
        from arexon.context import workspace_memory
        writer = self.open()
        self.remember(writer)
        writer.save()
        fresh = WorkspaceMemory(self.project, self.root, self.state, **self.options)
        read = workspace_memory._read
        withdrawn = False

        def change_generation(*args, **kwargs):
            nonlocal withdrawn
            result = read(*args, **kwargs)
            if not withdrawn:
                withdrawn = True
                self.assertEqual(writer.forget('fact'), ['fact'])
                writer.save()
            return result

        with patch.object(workspace_memory, '_read', side_effect=change_generation):
            self.assert_code('CONFLICT', lambda: fresh.search_relevant('VALUE'))
        self.assertEqual(fresh.search_relevant('VALUE')['entries'], [])

    def test_first_lazy_search_rechecks_each_source_once_but_later_search_is_fresh(self):
        memory = self.open()
        self.remember(memory)
        memory.save()
        from arexon.context import workspace_memory
        fresh = WorkspaceMemory(self.project, self.root, self.state, **self.options)
        with patch.object(workspace_memory, '_read', wraps=workspace_memory._read) as observed:
            self.assertEqual(len(fresh.search('VALUE')['entries']), 1)
        self.assertEqual(observed.call_count, 1)
        (self.root / 'code.py').write_bytes(b'VALUE = 2\n')
        self.assertEqual(fresh.search('VALUE')['entries'], [])

    def test_first_lazy_search_rejects_concurrent_fact_withdrawal(self):
        writer = self.open()
        self.remember(writer)
        writer.save()
        fresh = WorkspaceMemory(self.project, self.root, self.state, **self.options)
        from arexon.context import workspace_memory
        read = workspace_memory._read
        withdrawn = False

        def change_generation(*args, **kwargs):
            nonlocal withdrawn
            result = read(*args, **kwargs)
            if not withdrawn:
                withdrawn = True
                self.assertEqual(writer.forget('fact'), ['fact'])
                writer.save()
            return result

        with patch.object(workspace_memory, '_read', side_effect=change_generation):
            self.assert_code('CONFLICT', lambda: fresh.search('VALUE'))
        self.assertEqual(fresh.search('VALUE')['entries'], [])

    def test_deleted_source_suppresses_only_affected_facts_without_writing(self):
        memory = self.open()
        self.remember(memory, 'base', 'Base code fact')
        memory.remember('derived', 'Derived fact', paths=['notes.md'], parents=['base'])
        memory.remember('safe', 'Independent recovery note', paths=['notes.md'])
        memory.save()
        stored = (self.state / 'memory.json').read_bytes()
        (self.root / 'code.py').unlink()
        observed = self.open().search('recovery')
        self.assertEqual([x['entry_id'] for x in observed['entries']], ['safe'])
        self.assertEqual(observed['invalidated_entry_ids'], ['base', 'derived'])
        self.assertEqual((self.state / 'memory.json').read_bytes(), stored)
        with self.assertRaises(ValueError):
            self.remember(self.open())

    def test_detached_ancestor_cannot_be_reported_as_a_missing_source(self):
        from arexon.readers import snapshot as reader
        folder = self.root / 'nested'
        folder.mkdir()
        (folder / 'code.py').write_bytes(b'VALUE = 1\n')
        memory = self.open(source_paths=['nested/code.py'])
        memory.remember('fact', 'The module exposes VALUE.', paths=['nested/code.py'])
        memory.save()
        stored = (self.state / 'memory.json').read_bytes()
        (folder / 'code.py').unlink()
        exact_entry = reader._exact_entry

        def replace_ancestor(directory, name, **options):
            try:
                return exact_entry(directory, name, **options)
            except reader._MissingEntry:
                folder.rename(self.root / 'detached')
                folder.mkdir()
                (folder / 'code.py').write_bytes(b'VALUE = 1\n')
                raise

        with patch.object(reader, '_exact_entry', side_effect=replace_ancestor):
            self.assert_code('DRIFT', lambda: self.open(source_paths=['nested/code.py']))
        self.assertEqual((self.state / 'memory.json').read_bytes(), stored)
        self.assertEqual(self.open(source_paths=['nested/code.py']).search('VALUE')['entries'][0]['entry_id'], 'fact')

    def test_restore_refuses_stale_checkpoint_identity(self):
        memory = self.open()
        for version in ('One', 'Two'):
            self.remember(memory, text=f'{version} VALUE fact')
            memory.save()
        approved = memory.checkpoints()['previous']['digest']
        self.remember(memory, text='Three VALUE fact')
        memory.save()
        saved = (self.state / 'memory.json').read_bytes()
        self.assert_code('CONFLICT', lambda:memory.restore_previous(expected_digest=approved))
        self.assertEqual((self.state / 'memory.json').read_bytes(), saved)
        exact = memory.checkpoints()['previous']['digest']
        memory.restore_previous(expected_digest=exact)
        self.assertEqual(self.open().search('VALUE')['entries'][0]['text'], 'Two VALUE fact')

    def test_nested_facts_preserve_complete_parent_source_provenance(self):
        memory = self.open(); self.remember(memory, 'base', 'Base code fact')
        memory.remember('child', 'Child joins both sources', paths=['notes.md'], parents=['base'])
        child = memory.search('Child')['entries'][0]
        self.assertEqual(len(child['sources']), 2)
        self.assertEqual({p['digest'] for p in child['sources']},
            {'sha256:' + hashlib.sha256((self.root / name).read_bytes()).hexdigest()
             for name in ('code.py', 'notes.md')})
        self.assert_code('INCOMPLETE', lambda:memory.remember('bad', 'Bad', paths=['code.py'], parents=['missing']))

    def test_unchanged_save_does_not_publish_another_generation_or_operation(self):
        memory = self.open(); self.remember(memory); memory.save()
        raw = (self.state / 'memory.json').read_bytes()
        paths = {str(p.relative_to(self.state)) for p in self.state.rglob('*')}
        self.remember(memory)
        self.assertEqual(memory.save()['status'], 'UNCHANGED')
        self.assertEqual((self.state / 'memory.json').read_bytes(), raw)
        self.assertEqual({str(p.relative_to(self.state)) for p in self.state.rglob('*')}, paths)
        self.assertFalse((self.state / 'memory.json.previous').exists())

    def test_owner_edit_is_preserved_and_live_access_rejects_before_overwrite(self):
        memory = self.open(); self.remember(memory); memory.save()
        target = self.state / 'memory.json'; target.write_bytes(b'Owner edited the file.\n')
        for operation in (memory.save, lambda:memory.search('VALUE'), lambda:memory.forget('fact')):
            self.assert_code('CONFLICT', operation)
        self.assertEqual(target.read_bytes(), b'Owner edited the file.\n')
        with self.assertRaises(ValueError):self.open()
        self.assertEqual(target.read_bytes(), b'Owner edited the file.\n')

    def test_other_project_owner_scope_or_storage_root_cannot_adopt_saved_facts(self):
        memory = self.open(); self.remember(memory); memory.save()
        for options in ({'owner':'other-owner'}, {'permission_scope':identity('other-scope')}, {'source_paths':[]}):
            self.assert_code('DENIED', lambda options=options:self.open(**options))
        other = self.base / 'other'; other.mkdir()
        with self.assertRaises(ContractError):
            WorkspaceMemory.open(project(other), other, self.state, **self.options)
        moved = self.root / 'other-state'; moved.mkdir()
        shutil.copyfile(self.state / 'memory.json', moved / 'memory.json')
        self.assert_code('DENIED', lambda:WorkspaceMemory.open(self.project, self.root, moved, **self.options))

    def test_explicit_source_ceiling_rejects_unknown_and_traversal_paths(self):
        memory = self.open()
        for path in ('../outside.md', 'unknown.md', '/absolute.md'):
            with self.assertRaises(ValueError):memory.remember('bad', 'Not admitted', paths=[path])
        self.assertEqual(memory.statistics()['entries'], 0)
        self.assertFalse((self.state / 'memory.json').exists())

    def test_source_links_and_storage_links_fail_without_touching_target(self):
        memory = self.open()
        original = self.root / 'code.py'; original.unlink()
        outside = self.base / 'outside.py'; outside.write_bytes(b'Outside owner data.\n')
        original.symlink_to(outside)
        with self.assertRaises(ValueError):self.remember(memory)
        original.unlink(); original.write_bytes(b'VALUE = 1\n')
        os.link(original, self.base / 'hardlink.py')
        with self.assertRaises(ValueError):self.remember(memory)
        (self.base / 'hardlink.py').unlink()
        self.remember(memory)
        (self.state / 'memory.json').symlink_to(outside)
        with self.assertRaises(ValueError):memory.save()
        self.assertEqual(outside.read_bytes(), b'Outside owner data.\n')

    def test_previous_restore_is_explicit_fresh_and_never_replays_effects(self):
        memory = self.open(); self.remember(memory, text='First VALUE fact'); memory.save()
        self.remember(memory, text='Second VALUE fact'); memory.save()
        self.assertEqual(memory.statistics()['generation'], 2)
        restored = memory.restore_previous()
        self.assertEqual(restored['status'], 'SAVED'); self.assertEqual(restored['generation'], 3)
        self.assertEqual(restored['restored_from_generation'], 1)
        self.assertFalse(restored['grants_restored']); self.assertEqual(restored['external_effects'], 'NOT_REPLAYED')
        self.assertEqual(memory.search('VALUE')['entries'][0]['text'], 'First VALUE fact')
        (self.root / 'code.py').write_bytes(b'VALUE = 2\n')
        self.assertEqual(memory.restore_previous()['invalidated_entry_ids'], ['fact'])
        self.assertEqual(memory.search('VALUE')['entries'], [])

    def test_orphan_previous_requires_explicit_restore_instead_of_empty_state(self):
        memory = self.open(); self.remember(memory); memory.save()
        self.remember(memory, text='Another fact'); memory.save()
        (self.state / 'memory.json').unlink()
        self.assert_code('INCOMPLETE', self.open)
        fresh = WorkspaceMemory(self.project, self.root, self.state, **self.options)
        result = fresh.restore_previous()
        self.assertEqual(result['status'], 'SAVED')
        self.assertEqual(fresh.search('VALUE')['entries'][0]['text'], 'The module exposes VALUE.')

    def test_withdraw_deleted_source_after_restart_removes_derived_facts(self):
        memory = self.open(); self.remember(memory, 'base', 'Base code fact')
        memory.remember('child', 'Child code fact', paths=['code.py'], parents=['base']); memory.save()
        (self.root / 'code.py').unlink()
        fresh = WorkspaceMemory(self.project, self.root, self.state, **self.options)
        self.assertEqual(fresh.withdraw('code.py'), ['base', 'child'])
        fresh.save()
        reopened = self.open(source_paths=['notes.md'])
        self.assertEqual(reopened.search('code')['entries'], [])
        self.assert_code('DENIED', reopened.restore_previous)

    def test_two_cooperating_open_handles_cannot_overwrite_a_newer_generation(self):
        first, second = self.open(), self.open()
        self.remember(first, text='First writer'); first.save()
        self.assert_code('CONFLICT', lambda:self.remember(second, text='Stale writer'))
        self.assertEqual(self.open().search('writer')['entries'][0]['text'], 'First writer')

    def test_completed_journal_retention_allows_more_than_32_ordinary_saves(self):
        memory = self.open()
        for index in range(35):
            self.remember(memory, text='Version ' + str(index)); result = memory.save()
            self.assertEqual(result['journal_retention'], 'PRUNED_VERIFIED_COMPLETED_JOURNAL')
        self.assertEqual(self.open().statistics()['generation'], 35)
        self.assertEqual({p.name for p in (self.state / '.arexon-operations').iterdir()}, {'owner.json', 'lock'})
        self.assertTrue((self.state / 'memory.json.previous').is_file())

    def test_uncertain_cleanup_preserves_unknown_artifacts_but_reports_saved_bytes(self):
        memory = self.open(); self.remember(memory)
        original = WorkspaceMemory._prune_completed
        def unexpected(manager, operation_id, receipt):
            path = self.state / '.arexon-operations' / operation_id / 'unknown-owner-data'
            path.write_bytes(b'Preserve this unexpected data.')
            return original(manager, operation_id, receipt)
        with patch.object(WorkspaceMemory, '_prune_completed', staticmethod(unexpected)):
            result = memory.save()
        self.assertEqual(result['status'], 'SAVED'); self.assertEqual(result['journal_retention'], 'RETAINED_REQUIRES_REVIEW')
        path = self.state / '.arexon-operations' / result['operation_id'] / 'unknown-owner-data'
        self.assertEqual(path.read_bytes(), b'Preserve this unexpected data.')
        self.assertEqual(self.open().search('VALUE')['entries'][0]['entry_id'], 'fact')

    def test_controlled_interruption_between_files_is_not_called_cross_file_atomic(self):
        memory = self.open(); self.remember(memory, text='First fact'); memory.save()
        self.remember(memory, text='Second fact')
        original = OwnedChanges._publish
        def interrupted(manager, change, journal, index, **options):
            original(manager, change, journal, index, **options)
            if change.path == 'memory.json.previous':raise RuntimeError('Controlled owned fixture interruption')
        with patch.object(OwnedChanges, '_publish', interrupted):
            self.assert_code('INCOMPLETE', memory.save)
        self.assertEqual(self.open().search('fact')['entries'][0]['text'], 'First fact')
        self.assertTrue(any(p.is_dir() for p in (self.state / '.arexon-operations').iterdir()))

    def test_host_scope_mutation_is_denied_and_no_permissions_are_restored(self):
        memory = self.open(); self.remember(memory); memory.save()
        memory.permission_scope = identity('changed')
        self.assert_code('DENIED', lambda:memory.search('VALUE'))
        memory = self.open(); memory._ceiling = frozenset(['other.py'])
        self.assert_code('DENIED', lambda:memory.search('VALUE'))
        with self.assertRaises(TypeError):memory.__reduce__()

    def test_forget_last_fact_does_not_require_its_now_absent_source(self):
        memory = self.open(); self.remember(memory); memory.save()
        (self.root / 'code.py').unlink()
        self.assertEqual(memory.forget('fact'), ['fact'])
        memory.save()
        fresh = self.open(source_paths=[])
        self.assertEqual(fresh.statistics()['sources'], 0)
        self.assertEqual(fresh.search('VALUE')['entries'], [])
        payload = json.loads((self.state / 'memory.json').read_bytes())['payload']
        self.assertEqual(payload['references'], [])
        # The previous generation is deliberately retained; no all-copy erasure claim.
        previous = json.loads((self.state / 'memory.json.previous').read_bytes())
        self.assertEqual(previous['payload']['memory']['payload']['entries'][0]['entry_id'], 'fact')

    def test_cold_forget_of_missing_source_fact_revalidates_remaining_independent_facts(self):
        memory = self.open(); self.remember(memory)
        memory.remember('safe', 'Independent recovery note', paths=['notes.md']); memory.save()
        (self.root / 'code.py').unlink()
        fresh = WorkspaceMemory(self.project, self.root, self.state, **self.options)
        self.assertEqual(fresh.forget('fact'), ['fact'])
        fresh.save()
        reopened = self.open(source_paths=['notes.md'])
        self.assertEqual(reopened.statistics()['sources'], 1)
        self.assertEqual([x['entry_id'] for x in reopened.search('recovery')['entries']], ['safe'])


if __name__ == '__main__':
    unittest.main()
