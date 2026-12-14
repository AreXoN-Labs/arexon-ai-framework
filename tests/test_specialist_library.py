"""Selective import through the existing catalog and owned-file transaction."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from arexon.library import SkillLibrary
from arexon.workflows.operations import OwnedChanges


class SpecialistLibraryTests(unittest.TestCase):
    def setUp(self):
        self.bodies = {}
        self.reads = []
        self.rows = []
        for key, dependencies in [('specialist-testing', []), ('specialist-python', ['specialist-testing']), ('specialist-writing', [])]:
            path = 'skills/' + key + '/SKILL.md'
            body = ('---\nname: ' + key + '\ndescription: "Focused procedure"\nlicense: MIT\n---\nUse the actual task inputs.\n').encode()
            self.bodies[path] = body
            self.rows.append(dict(id=key, description='Focused procedure', requires=dependencies, path=path,
                                  digest='sha256:' + hashlib.sha256(body).hexdigest(), references=[]))
        self.manifest = dict(format_version='1.0', library_id='arexon-specialists-v1', license_expression='MIT', entries=self.rows)
        self.existing_body = b'Preserve project scope.\n'
        self.existing = dict(format_version='1.0', license_expression='MIT', entries=[dict(id='project-quality', kind='SKILL', path='guidance/project-quality.md', description='Project rules', requires=[], mandatory=True)])
        self.raw_existing = json.dumps(self.existing).encode()
        self.files = {'guidance/project-quality.md': self.existing_body}

    def library(self):
        def read(path):
            self.reads.append(path)
            return self.bodies[path]
        return SkillLibrary(json.dumps(self.manifest).encode(), read)

    def test_discovery_reads_no_instruction_bodies(self):
        library = self.library()
        self.assertEqual(len(library.catalog()['entries']), 3)
        self.assertEqual(self.reads, [])
        self.assertNotIn('Use the actual', json.dumps(library.catalog()))

    def test_selection_closes_dependencies_without_writing_or_agents(self):
        result = self.library().materialize(['specialist-python'])
        self.assertEqual({row['id'] for row in result['entries']}, {'specialist-python', 'specialist-testing'})
        self.assertNotIn('skills/specialist-writing/SKILL.md', self.reads)
        self.assertEqual(result['observations']['agents_launched'], 0)
        self.assertIsNone(result['observations']['actual_token_usage'])

    def test_tampered_selected_source_is_not_delivered(self):
        library = self.library()
        self.bodies[self.rows[1]['path']] += b'Changed source'
        with self.assertRaises(ValueError):
            library.materialize(['specialist-python'])

    def test_unknown_duplicate_empty_and_large_selection_reject(self):
        for selected in ([], ['missing'], ['specialist-python'] * 2, ['specialist-python'] * 32):
            with self.subTest(selected=selected), self.assertRaises(ValueError):
                self.library().materialize(selected)

    def test_cycle_missing_dependency_and_path_escape_reject(self):
        for mutate in ('cycle', 'missing', 'path', 'license'):
            with self.subTest(mutate=mutate):
                self.setUp()
                if mutate == 'cycle': self.rows[0]['requires'] = ['specialist-python']
                elif mutate == 'missing': self.rows[0]['requires'] = ['unknown']
                elif mutate == 'path': self.rows[0]['path'] = '../../private'
                else: self.manifest['license_expression'] = 'UNKNOWN'
                with self.assertRaises(ValueError): self.library()

    def test_existing_rules_and_unrelated_entries_are_preserved(self):
        changes, result = self.library().import_changes(self.raw_existing, self.files, ['specialist-python'])
        self.assertEqual(len(changes), 3)
        self.assertEqual(changes[-1].path, 'guidance/catalog.json')
        self.assertEqual(changes[-1].before, self.raw_existing)
        new = json.loads(changes[-1].after)
        self.assertEqual(new['entries'][0], self.existing['entries'][0])
        self.assertTrue(new['entries'][0]['mandatory'])
        self.assertEqual(result['selected'], 2)

    def test_same_import_is_idempotent_and_modified_files_are_protected(self):
        library = self.library()
        changes, _ = library.import_changes(self.raw_existing, self.files, ['specialist-python'])
        newfiles = dict(self.files, **{c.path: c.after for c in changes[:-1]})
        self.assertEqual(library.import_changes(changes[-1].after, newfiles, ['specialist-python'])[0], ())
        newfiles['guidance/specialists/specialist-python.md'] += b'User edits'
        with self.assertRaises(ValueError):
            library.import_changes(changes[-1].after, newfiles, ['specialist-python'])

    def test_existing_id_or_casefold_path_cannot_be_taken_over(self):
        for conflict in ('id', 'path'):
            self.setUp()
            row = self.existing['entries'][0]
            if conflict == 'id': row['id'] = 'specialist-python'
            else:
                row['path'] = 'guidance/SPECIALISTS/specialist-python.md'
                self.files[row['path']] = self.existing_body
            with self.subTest(conflict=conflict), self.assertRaises(ValueError):
                self.library().import_changes(json.dumps(self.existing).encode(), self.files, ['specialist-python'])

    def test_actual_owned_apply_and_rollback_preserve_original_catalog(self):
        changes, _ = self.library().import_changes(self.raw_existing, self.files, ['specialist-python'])
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root/'guidance/specialists').mkdir(parents=True)
            (root/'guidance/catalog.json').write_bytes(self.raw_existing)
            (root/'guidance/project-quality.md').write_bytes(self.existing_body)
            with OwnedChanges(str(root), 'specialist-library') as manager:
                plan = manager.plan('import-1', changes, publication_order=[c.path for c in changes])
                applied = manager.apply(plan)
                self.assertEqual(applied['status'], 'APPLIED')
                self.assertEqual((root/'guidance/catalog.json').read_bytes(), changes[-1].after)
                self.assertEqual(manager.rollback(plan)['status'], 'ROLLED_BACK')
            self.assertEqual((root/'guidance/catalog.json').read_bytes(), self.raw_existing)
            self.assertFalse((root/'guidance/specialists/specialist-python.md').exists())
            self.assertEqual((root/'guidance/project-quality.md').read_bytes(), self.existing_body)

    def test_instruction_frontmatter_must_bind_the_selected_identity(self):
        raw = self.bodies[self.rows[1]['path']].replace(b'name: specialist-python', b'name: specialist-writing')
        self.bodies[self.rows[1]['path']] = raw
        self.rows[1]['digest'] = 'sha256:' + hashlib.sha256(raw).hexdigest()
        with self.assertRaises(ValueError):
            self.library().materialize(['specialist-python'])

    def test_partial_body_publication_keeps_original_catalog_until_last(self):
        changes, _ = self.library().import_changes(self.raw_existing, self.files, ['specialist-python'])
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root/'guidance/specialists').mkdir(parents=True)
            (root/'guidance/catalog.json').write_bytes(self.raw_existing)
            observed = []
            def after_first_body(phase, path):
                if phase == 'AFTER_PUBLISH':
                    observed.append(path)
                    if path != 'guidance/catalog.json':
                        raise RuntimeError('Owned injected interruption after first body')
            with OwnedChanges(str(root), 'specialist-library', on_event=after_first_body) as manager:
                plan = manager.plan('import-partial', changes, publication_order=[c.path for c in changes])
                receipt = manager.apply(plan)
                self.assertEqual(receipt['status'], 'PARTIAL')
                self.assertEqual((root/'guidance/catalog.json').read_bytes(), self.raw_existing)
                self.assertEqual(observed, [changes[0].path])

    def test_manifest_is_observably_published_after_every_body(self):
        changes, _ = self.library().import_changes(self.raw_existing, self.files, ['specialist-python'])
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root/'guidance/specialists').mkdir(parents=True)
            (root/'guidance/catalog.json').write_bytes(self.raw_existing)
            observed = []
            def observe(phase, path):
                if phase == 'AFTER_PUBLISH':
                    observed.append(path)
                    if path == 'guidance/catalog.json':
                        self.assertTrue(all((root/c.path).read_bytes() == c.after for c in changes[:-1]))
                    else:
                        self.assertEqual((root/'guidance/catalog.json').read_bytes(), self.raw_existing)
            with OwnedChanges(str(root), 'specialist-library', on_event=observe) as manager:
                plan = manager.plan('import-ordered', changes, publication_order=[c.path for c in changes])
                self.assertEqual(manager.apply(plan)['status'], 'APPLIED')
            self.assertEqual(observed, [c.path for c in changes])

    def test_publication_order_cannot_widen_omit_or_duplicate_changes(self):
        changes, _ = self.library().import_changes(self.raw_existing, self.files, ['specialist-python'])
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root/'guidance/specialists').mkdir(parents=True)
            (root/'guidance/catalog.json').write_bytes(self.raw_existing)
            with OwnedChanges(str(root), 'specialist-library') as manager:
                for order in ([], [changes[0].path]*3, [c.path for c in changes]+['outside'], [None]*3):
                    with self.subTest(order=order), self.assertRaises(ValueError):
                        manager.plan('invalid', changes, publication_order=order)
            self.assertFalse((root/'.arexon-operations').exists())

    def test_recovery_requires_same_exact_publication_sequence(self):
        changes, _ = self.library().import_changes(self.raw_existing, self.files, ['specialist-python'])
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root/'guidance/specialists').mkdir(parents=True)
            (root/'guidance/catalog.json').write_bytes(self.raw_existing)
            order = [c.path for c in changes]
            with OwnedChanges(str(root), 'specialist-library') as manager:
                plan = manager.plan('ordered', changes, publication_order=order)
                self.assertEqual(manager.apply(plan)['status'], 'APPLIED')
            with OwnedChanges(str(root), 'specialist-library') as manager:
                with self.assertRaises(ValueError):
                    manager.plan('ordered', changes, recovery=True)
                plan = manager.plan('ordered', changes, recovery=True, publication_order=order)
                self.assertEqual(manager.reconcile(plan)['status'], 'APPLIED')


if __name__ == '__main__':
    unittest.main()
