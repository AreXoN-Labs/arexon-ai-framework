"""Pure supplied-record memory: no filesystem, native client or model qualification."""
from pathlib import Path
from contextlib import ExitStack
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from arexon.context.memory import ProjectMemory
from arexon.contracts.validation import ContractError, identity, canonical, strict_json


SCOPE = identity({'policy': 'trusted-local', 'project': 'demo'})
ACCESS = dict(project_id='demo', current_scope=SCOPE)


def pin(name='guide', revision=1, content='guide'):
    return dict(source_id=name, revision=revision, digest=identity(content))


class ProjectMemoryTests(unittest.TestCase):
    def setUp(self):
        self.memory = ProjectMemory('demo', SCOPE)
        self.source = pin()
        self.memory.set_source(self.source, **ACCESS)

    def remember(self, entry_id, text, **kwargs):
        return self.memory.remember(entry_id, text, sources=[self.source],
            transformation='supplied-fact-v1', confidence=80, **kwargs, **ACCESS)

    def test_exact_provenance_and_deterministic_search(self):
        self.remember('b', 'SQLite recovery requires verified backups')
        self.remember('a', 'SQLite recovery requires verified backups')
        result = self.memory.search('RECOVERY SQLite', **ACCESS)
        self.assertEqual([x['entry_id'] for x in result['entries']], ['a', 'b'])
        self.assertEqual(result['entries'][0]['sources'], [self.source])
        self.assertEqual(result['current_authority'], 'NOT_ADMITTED')
        self.assertFalse(result['cache_hit'])
        self.assertTrue(self.memory.search('SQLite recovery', **ACCESS)['cache_hit'])

    def test_changed_source_invalidates_transitive_dependents_only(self):
        self.remember('base', 'SQLite recovery')
        self.remember('derived', 'Recovery summary', parents=['base'])
        other = pin('other')
        self.memory.set_source(other, **ACCESS)
        self.memory.remember('safe', 'Unaffected', sources=[other],
            transformation='supplied-fact-v1', confidence=90, **ACCESS)
        self.assertEqual(self.memory.set_source(pin(revision=2), **ACCESS), ['base', 'derived'])
        self.assertIsNone(self.memory.get('base', **ACCESS))
        self.assertEqual(self.memory.get('safe', **ACCESS)['text'], 'Unaffected')

    def reject(self, action, code):
        with self.assertRaises(ContractError) as caught:
            action()
        self.assertEqual(caught.exception.code, code)

    def test_scope_and_project_binding_are_checked_on_every_operation(self):
        self.remember('fact', 'Secret synthetic text')
        for access in (dict(project_id='other', current_scope=SCOPE),
                       dict(project_id='demo', current_scope=identity('other'))):
            for operation in (lambda:self.memory.get('fact', **access),
                              lambda:self.memory.search('Secret', **access),
                              lambda:self.memory.forget('fact', **access),
                              lambda:self.memory.snapshot(**access),
                              lambda:self.memory.statistics(**access),
                              lambda:self.memory.set_source(self.source, **access),
                              lambda:self.memory.withdraw_source('guide', **access),
                              lambda:self.memory.remember('bad', 'Secret', sources=[self.source],
                                  transformation='supplied', confidence=80, **access)):
                self.reject(operation, 'DENIED')
        self.assertEqual(self.memory.get('fact', **ACCESS)['text'], 'Secret synthetic text')

    def test_forget_removes_transitive_text_from_cache_and_exports(self):
        self.remember('fact', 'Unique sensitive original')
        self.remember('derived', 'Unique sensitive derivative', parents=['fact'])
        self.remember('indirect', 'Unique sensitive indirect', parents=['derived'])
        self.memory.search('Unique', **ACCESS)
        self.assertEqual(self.memory.forget('fact', **ACCESS), ['derived', 'fact', 'indirect'])
        self.assertEqual(self.memory.search('Unique', **ACCESS)['entries'], [])
        self.assertNotIn(b'sensitive', self.memory.snapshot(**ACCESS))
        self.assertEqual(self.memory.forget('fact', **ACCESS), [])

    def test_withdrawal_and_same_pin_version_changes(self):
        self.remember('fact', 'Backups')
        self.assertEqual(self.memory.set_source(dict(self.source), **ACCESS), [])
        self.assertEqual(self.memory.set_source(pin(revision=2), **ACCESS), ['fact'])
        fresh = pin(revision=2)
        self.memory.remember('fact', 'Backups', sources=[fresh], transformation='supplied',
                             confidence=80, **ACCESS)
        self.assertEqual(self.memory.withdraw_source('guide', **ACCESS), ['fact'])
        self.reject(lambda:self.remember('stale', 'Old source'), 'DRIFT')

    def test_unknown_stale_duplicate_sources_and_missing_parent_reject(self):
        for sources in ([pin('missing')], [pin(revision=2)], [pin(content='changed')]):
            self.reject(lambda:self.memory.remember('bad', 'fact', sources=sources,
                transformation='supplied', confidence=80, **ACCESS), 'DRIFT')
        self.reject(lambda:self.memory.remember('bad', 'fact', sources=[self.source]*2,
            transformation='supplied', confidence=80, **ACCESS), 'CONFLICT')
        self.reject(lambda:self.remember('bad', 'fact', parents=['missing']), 'INCOMPLETE')
        self.assertEqual(self.memory.statistics(**ACCESS)['entries'], 0)

    def test_parent_provenance_cannot_be_dropped_or_cycle_created(self):
        self.remember('fact', 'Original')
        other = pin('other')
        self.memory.set_source(other, **ACCESS)
        self.reject(lambda:self.memory.remember('derived', 'Summary', sources=[other],
            parents=['fact'], transformation='summary-v1', confidence=50, **ACCESS), 'INCOMPLETE')
        self.remember('child', 'Derived', parents=['fact'])
        self.reject(lambda:self.remember('fact', 'Replaced', parents=['child']), 'CONFLICT')
        self.assertEqual(self.memory.get('fact', **ACCESS)['text'], 'Original')

    def test_updating_fact_invalidates_children_and_caches_atomically(self):
        self.remember('fact', 'Initial')
        self.remember('child', 'Derived', parents=['fact'])
        self.memory.search('Initial', **ACCESS)
        self.assertEqual(self.remember('fact', 'Updated'), ['child'])
        self.assertEqual(self.memory.search('Initial', **ACCESS)['entries'], [])
        self.assertEqual(self.memory.search('Updated', **ACCESS)['entries'][0]['entry_id'], 'fact')

    def test_snapshot_roundtrip_uses_fresh_pins_and_preserves_no_grants_or_cache(self):
        self.remember('z-parent', 'Recovery guide')
        self.remember('a-child', 'Recovery summary', parents=['z-parent'])
        self.memory.search('Recovery', **ACCESS)
        raw = self.memory.snapshot(**ACCESS)
        capacity = ProjectMemory._checkpoint_capacity
        with patch.object(ProjectMemory, '_checkpoint_capacity', autospec=True, side_effect=capacity) as check:
            restored = ProjectMemory.from_snapshot(raw, current_sources=[self.source], **ACCESS)
        check.assert_called_once()
        self.assertEqual(restored.snapshot(**ACCESS), raw)
        self.assertEqual(restored.statistics(**ACCESS)['cache_entries'], 0)
        self.assertFalse(restored.search('Recovery', **ACCESS)['cache_hit'])
        self.assertEqual(restored.search('Recovery', **ACCESS)['current_authority'], 'NOT_ADMITTED')
        for sources in ([], [pin(revision=2)], [pin(content='changed')]):
            self.reject(lambda:ProjectMemory.from_snapshot(raw, current_sources=sources, **ACCESS), 'DRIFT')
        self.reject(lambda:ProjectMemory.from_snapshot(raw, current_sources=[self.source],
                                                        max_text_bytes=24, **ACCESS), 'INCOMPLETE')

    def test_snapshots_cannot_cross_project_or_permission_scope(self):
        raw = self.memory.snapshot(**ACCESS)
        for access in (dict(project_id='other', current_scope=SCOPE),
                       dict(project_id='demo', current_scope=identity('different'))):
            self.reject(lambda:ProjectMemory.from_snapshot(raw, current_sources=[self.source], **access), 'DENIED')

    def test_snapshot_corruption_unknown_fields_and_false_claims_reject(self):
        self.remember('fact', 'Original')
        original = strict_json(self.memory.snapshot(**ACCESS))
        original['payload']['entries'][0]['text'] = 'Tampered'
        self.reject(lambda:ProjectMemory.from_snapshot(canonical(original), current_sources=[self.source], **ACCESS), 'DRIFT')
        for mutate, code in ((lambda p:p.update(schema='future'), 'UNSUPPORTED'),
                             (lambda p:p.update(durability='CRASH_DURABLE'), 'INVALID_INPUT'),
                             (lambda p:p.update(grant=True), 'INVALID_INPUT'),
                             (lambda p:p['entries'][0].update(text='Changed'), 'DRIFT'),
                             (lambda p:p['entries'][0].update(parents=['missing']), 'INCOMPLETE'),
                             (lambda p:p['entries'].append(dict(p['entries'][0])), 'CONFLICT')):
            value = strict_json(self.memory.snapshot(**ACCESS))
            mutate(value['payload'])
            value['checksum'] = identity(value['payload'])
            self.reject(lambda:ProjectMemory.from_snapshot(canonical(value), current_sources=[self.source], **ACCESS), code)
        for raw in (b'{"payload":{},"payload":{}}', b'{"x":NaN}', b'{}', b'\xff'):
            self.reject(lambda:ProjectMemory.from_snapshot(raw, current_sources=[self.source], **ACCESS), 'INVALID_INPUT')

    def test_retention_and_cache_limits_are_explicit_and_no_partial_write_occurs(self):
        memory = ProjectMemory('demo', SCOPE, max_entries=2, max_sources=1,
                               max_text_bytes=8, max_cache_entries=1)
        memory.set_source(self.source, **ACCESS)
        def remember(key, text):
            return memory.remember(key, text, sources=[self.source],
                transformation='supplied', confidence=80, **ACCESS)
        remember('a', 'one')
        remember('b', 'two')
        self.reject(lambda:remember('c', 'x'), 'INCOMPLETE')
        self.reject(lambda:remember('a', 'long replacement'), 'INCOMPLETE')
        self.assertEqual(memory.get('a', **ACCESS)['text'], 'one')
        self.reject(lambda:memory.set_source(pin('other'), **ACCESS), 'INCOMPLETE')
        memory.search('one', limit=1, **ACCESS)
        memory.search('two', limit=1, **ACCESS)
        self.assertFalse(memory.search('one', limit=1, **ACCESS)['cache_hit'])
        self.assertEqual(memory.statistics(**ACCESS)['cache_entries'], 1)
        self.assertEqual(len(memory.search('one', **ACCESS)['entries']), 1)
        self.reject(lambda:ProjectMemory.from_snapshot(memory.snapshot(**ACCESS),
            max_entries=1, current_sources=[self.source], **ACCESS), 'INVALID_INPUT')

    def test_results_are_detached_and_input_order_does_not_change_checkpoint(self):
        other = pin('other')
        self.memory.set_source(other, **ACCESS)
        self.remember('b', 'SQLite guide')
        self.remember('a', 'SQLite guide')
        result = self.memory.search('sqlite', **ACCESS)
        result['entries'][0]['sources'][0]['revision'] = 999
        result['entries'][0]['text'] = 'Forged'
        self.assertEqual(self.memory.get('a', **ACCESS)['text'], 'SQLite guide')
        copy = ProjectMemory('demo', SCOPE)
        copy.set_source(other, **ACCESS)
        copy.set_source(self.source, **ACCESS)
        for key in ('a', 'b'):
            copy.remember(key, 'SQLite guide', sources=[self.source],
                transformation='supplied-fact-v1', confidence=80, **ACCESS)
        self.assertEqual(copy.snapshot(**ACCESS), self.memory.snapshot(**ACCESS))

    def test_search_is_unicode_normalized_but_not_semantic_or_complete_delivery(self):
        self.remember('fact', 'CAFÉ sqlite')
        result = self.memory.search('cafe\u0301', **ACCESS)
        self.assertEqual([x['entry_id'] for x in result['entries']], ['fact'])
        self.assertEqual(result['client_delivery'], 'UNKNOWN')
        self.assertIsNone(result['native_token_usage'])
        self.assertEqual(self.memory.search('coffee', **ACCESS)['entries'], [])

    def test_ingress_rejects_bad_types_limits_and_callback_objects(self):
        class Trap(str):
            def __eq__(self, value):
                raise AssertionError('custom equality executed')
        for entry_id, text, confidence in (('bad', '', 80), ('bad', '\ud800', 80), ('bad', 'x'*65537, 80),
                                           ('bad', 'x', True), (Trap('bad'), 'x', 80)):
            self.reject(lambda:self.memory.remember(entry_id, text, sources=[self.source],
                transformation='supplied', confidence=confidence, **ACCESS), 'INVALID_INPUT')
        for query in ('', '!!!', '\ud800', 'x'*4097, Trap('word')):
            self.reject(lambda:self.memory.search(query, **ACCESS), 'INVALID_INPUT')
        for limit in (True, 0, 257):
            self.reject(lambda:self.memory.search('word', limit=limit, **ACCESS), 'INVALID_INPUT')
        for source in (dict(self.source, grant=True), dict(self.source, revision=True)):
            self.reject(lambda:self.memory.set_source(source, **ACCESS), 'INVALID_INPUT')

    def test_metadata_capacity_keeps_every_accepted_state_exportable(self):
        memory = ProjectMemory('demo', SCOPE, max_entries=64, max_sources=128)
        sources = [pin('s' + 'x'*120 + str(index)) for index in range(128)]
        for source in sources:
            memory.set_source(source, **ACCESS)
        accepted = 0
        for index in range(64):
            try:
                memory.remember('fact-' + str(index), 'fact', sources=sources,
                    transformation='supplied', confidence=80, **ACCESS)
            except ContractError as error:
                self.assertEqual(error.code, 'INCOMPLETE')
                break
            accepted += 1
        self.assertGreater(accepted, 0)
        self.assertLess(accepted, 64)
        raw = memory.snapshot(**ACCESS)
        self.assertLessEqual(len(raw), 1048576)
        self.assertEqual(len(strict_json(raw)['payload']['entries']), accepted)

    def test_memory_and_snapshot_lifecycle_never_perform_io(self):
        def denied(*args, **kwargs):
            raise AssertionError('memory attempted IO')
        with ExitStack() as stack:
            for target in ('builtins.open', 'io.open', 'os.open', 'pathlib.Path.open',
                           'socket.socket', 'subprocess.Popen', 'arexon.contracts.validation.registry'):
                stack.enter_context(patch(target, side_effect=denied))
            self.remember('fact', 'SQLite recovery')
            self.memory.search('recovery', **ACCESS)
            restored = ProjectMemory.from_snapshot(self.memory.snapshot(**ACCESS),
                current_sources=[self.source], **ACCESS)
            restored.forget('fact', **ACCESS)


if __name__ == '__main__':
    unittest.main()
