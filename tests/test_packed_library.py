"""Bounded native catalog: selected bodies, fresh integrity and routing pins."""
import copy
import hashlib
import json
import unittest

from arexon.library.packed import PackedLibrary
from arexon.extensions.catalog import task_digest


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


class PackedLibraryTests(unittest.TestCase):
    def setUp(self):
        self.reads = []
        self.assets = {}
        self.rows = []
        records = []
        for key, kind, domain, requires in [
                ('specialist-testing', 'SKILL', 'engineering', []),
                ('specialist-python', 'SKILL', 'engineering', ['specialist-testing']),
                ('agent-reviewer', 'AGENT', 'review', ['specialist-testing'])]:
            directory, filename = ('agents', 'AGENT.md') if kind == 'AGENT' else ('skills', 'SKILL.md')
            text = '---\nname: ' + key + '\ndescription: "Focused fixture"\nlicense: MIT\n---\nExercise the actual scoped task and check the outcome.\n'
            raw = text.encode()
            row = dict(id=key, kind=kind, domain=domain, description='Focused fixture', requires=requires,
                       activation=['A requested scoped fixture'], acceptance=['Observed exact task outcome'],
                       license_expression='MIT', authors=['AreXoN Labs'], origin='ORIGINAL',
                       design_references=[], path=directory+'/'+key+'/'+filename, digest=digest(raw),
                       asset='bundles/part-00.json', byte_length=len(raw))
            self.rows.append(row)
            records.append(dict(id=key, text=text))
        for index in range(8):
            self.assets['bundles/part-'+str(index).zfill(2)+'.json'] = encoded(dict(format_version='1.0', entries=records if index == 0 else []))
        self.manifest = dict(format_version='2.0', library_id='arexon-native-v2', license_expression='MIT', entries=self.rows,
                             assets={path:dict(digest=digest(raw), byte_length=len(raw)) for path,raw in self.assets.items()})

    def library(self):
        def reader(path):
            self.reads.append(path)
            return self.assets[path]
        return PackedLibrary(encoded(self.manifest), reader)

    def choice(self, library, task='Review Python'):
        return dict(catalog_digest=library.digest, task_digest=task_digest(task), skills=['specialist-python'],
                    agents=['agent-reviewer'], confidence='HIGH', reason='Implementation and requested distinct review')

    def test_domain_and_paged_metadata_never_acquire_instruction_assets(self):
        library = self.library()
        domains = library.domains()
        self.assertEqual(sum(row['count'] for row in domains['domains']), 3)
        first = library.catalog(limit=1)
        self.assertEqual(len(first['entries']), 1)
        self.assertEqual(library.catalog(offset=1, limit=2, expected=first['view_digest'])['next_offset'], None)
        self.assertEqual(len(library.catalog(domain='engineering')['entries']), 2)
        self.assertEqual(self.reads, [])
        self.assertEqual(first['routing'][first['entries'][0]['id']]['activation'], ['A requested scoped fixture'])

    def test_metadata_page_copies_only_selected_rows(self):
        from unittest.mock import patch
        library = self.library()
        with patch.object(library._catalog, 'rows', wraps=library._catalog.rows) as rows:
            page = library.catalog(domain='engineering', limit=1)
        self.assertEqual([entry['id'] for entry in page['entries']], ['specialist-python'])
        rows.assert_called_once_with(ids=['specialist-python'])
        page['entries'][0]['requires'].clear()
        self.assertEqual(library.catalog(domain='engineering', limit=1)['entries'][0]['requires'],
                         ['specialist-testing'])
        self.assertEqual(self.reads, [])

    def test_pagination_pin_cannot_mix_domains_or_kinds(self):
        library = self.library()
        page = library.catalog(domain='engineering',limit=1)
        with self.assertRaises(ValueError):
            library.catalog(domain='review',offset=1,expected=page['view_digest'])
        with self.assertRaises(ValueError):
            library.catalog(kind='AGENT',offset=1,expected=page['view_digest'])

    def test_full_metadata_has_activation_acceptance_and_rights_without_body_reads(self):
        library = self.library()
        description = library.describe('specialist-python')['entry']
        self.assertEqual(description['acceptance'], ['Observed exact task outcome'])
        self.assertEqual(description['license_expression'], 'MIT')
        description['activation'].append('Caller mutation')
        self.assertEqual(len(library.describe('specialist-python')['entry']['activation']), 1)
        self.assertEqual(self.reads, [])

    def test_domain_index_supports_broad_then_specific_disclosure(self):
        self.rows[0]['domain'] = 'engineering/core'
        self.rows[1]['domain'] = 'engineering/python'
        library = self.library()
        root = next(row for row in library.domains()['domains'] if row['id'] == 'engineering')
        self.assertEqual(root['count'], 2)
        self.assertTrue(root['subdomains'])
        self.assertEqual(len(library.domains(prefix='engineering')['domains']), 2)
        self.assertEqual(library.catalog(domain='engineering')['total'], 2)
        self.assertEqual(library.catalog(domain='engineering/python')['total'], 1)
        self.assertEqual(self.reads, [])

    def test_selection_retains_skill_dependencies_and_requested_agent(self):
        library = self.library()
        choice = library.select(self.choice(library), task='Review Python')
        self.assertEqual(choice['skill_ids'], ['specialist-python', 'specialist-testing'])
        self.assertEqual(choice['agent_ids'], ['agent-reviewer'])
        result = library.materialize(choice['skill_ids']+choice['agent_ids'])
        self.assertEqual(len(result['bodies']), 3)
        self.assertEqual(self.reads, ['bundles/part-00.json'])
        self.assertIsNone(result['observations']['actual_token_usage'])
        self.assertEqual(result['observations']['agents_launched'], 0)

    def test_materialization_copies_only_selected_metadata_and_dependencies(self):
        from unittest.mock import patch
        library = self.library()
        with patch.object(library._catalog, 'rows', wraps=library._catalog.rows) as rows:
            result = library.materialize(['specialist-python'])
        expected = ['specialist-python', 'specialist-testing']
        rows.assert_called_once_with(ids=expected)
        self.assertEqual([entry['id'] for entry in result['entries']], expected)
        result['entries'][0]['requires'].clear()
        self.assertEqual(library.materialize(['specialist-python'])['entries'][0]['requires'],
                         ['specialist-testing'])

    def test_rule_template_and_workflow_are_guidance_not_executable_agents(self):
        for kind,prefix,directory,filename in [('RULE','rule-','rules','RULE.md'),('TEMPLATE','template-','templates','TEMPLATE.md'),('WORKFLOW','workflow-','workflows','WORKFLOW.md')]:
            self.setUp()
            row=self.rows[0];old=row['id'];key=prefix+'fixture'
            row.update(id=key,kind=kind,path=directory+'/'+key+'/'+filename)
            for other in self.rows[1:]:other['requires']=[key]
            asset='bundles/part-00.json';data=json.loads(self.assets[asset]);data['entries'][0]['id']=key
            data['entries'][0]['text']=data['entries'][0]['text'].replace(old,key)
            raw=data['entries'][0]['text'].encode();row.update(digest=digest(raw),byte_length=len(raw))
            self.assets[asset]=encoded(data);self.manifest['assets'][asset]=dict(digest=digest(self.assets[asset]),byte_length=len(self.assets[asset]))
            library=self.library();result=library.materialize(['specialist-python'])
            with self.subTest(kind=kind):
                self.assertEqual({entry['id'] for entry in result['entries']},{key,'specialist-python'})
                self.assertEqual({entry['kind'] for entry in result['entries']},{'SKILL'})
                self.assertEqual(result['observations']['agents_launched'],0)

    def test_manifest_validation_rejects_c0_controls_and_keeps_unicode(self):
        self.rows[0]['description']='Résumé — guidance'
        self.library()
        for control in ('\x00','\x1f','\n'):
            with self.subTest(control=control):
                self.rows[0]['description']='invalid'+control+'description'
                with self.assertRaises(ValueError):
                    self.library()

    def test_decoded_cache_rechecks_current_asset_bytes_before_hit(self):
        library = self.library()
        library.materialize(['specialist-python'])
        library.materialize(['specialist-python'])
        self.assertEqual(library.statistics()['cache_hits'], 1)
        self.assertEqual(library.statistics()['asset_reads'], 2)
        self.assets['bundles/part-00.json'] += b'changed'
        with self.assertRaises(ValueError):
            library.materialize(['specialist-python'])
        self.assertEqual(library.statistics()['cache_hits'], 1)

    def test_rule_selection_reader_verifies_each_asset_once_and_rechecks_on_next_selection(self):
        library = self.library()
        read = library.selected_body_reader()
        keys = [row['id'] for row in self.rows if row['asset']=='bundles/part-00.json']
        self.assertTrue(keys)
        for key in keys:
            self.assertTrue(read(key))
            self.assertTrue(read(key))
        self.assertEqual(library.statistics()['asset_reads'], 1)
        self.assets['bundles/part-00.json'] += b'changed'
        with self.assertRaises(ValueError):
            library.selected_body_reader()(keys[0])

    def test_activation_change_invalidates_cached_model_decision(self):
        old = self.library()
        decision = self.choice(old)
        self.rows[1]['activation'] = ['A different user intent']
        new = self.library()
        self.assertNotEqual(old.digest, new.digest)
        with self.assertRaises(ValueError):
            new.select(decision, task='Review Python')

    def test_task_pin_unknown_ids_and_unjustified_confidence_fail(self):
        library = self.library()
        for changes in (dict(task_digest=task_digest('other')), dict(agents=['unknown']), dict(confidence='LOW')):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                library.select(dict(self.choice(library), **changes), task='Review Python')

    def test_unknown_origin_or_license_cannot_become_approved_copy(self):
        for field,value in [('origin','ADAPTED'),('license_expression','UNKNOWN')]:
            self.setUp()
            self.rows[0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.library()

    def test_dangling_cycle_agent_dependency_and_escaping_path_fail(self):
        for mutation in ('dangling', 'cycle', 'agent', 'path'):
            self.setUp()
            if mutation == 'dangling': self.rows[0]['requires'] = ['missing']
            if mutation == 'cycle': self.rows[0]['requires'] = ['specialist-python']
            if mutation == 'agent': self.rows[0]['requires'] = ['agent-reviewer']
            if mutation == 'path': self.rows[0]['path'] = '../outside'
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.library()

    def test_project_import_uses_existing_owned_change_contract_and_preserves_rules(self):
        library = self.library()
        existing = encoded(dict(format_version='1.0', license_expression='MIT', entries=[
            dict(id='project-quality', kind='SKILL', path='guidance/rules.md', description='Required project rules', requires=[], mandatory=True)]))
        changes,report = library.import_changes(existing, {'guidance/rules.md':b'Preserve scope'}, ['agent-reviewer'])
        self.assertEqual(report['selected'], 2)
        self.assertEqual(changes[-1].path, 'guidance/catalog.json')
        rows = json.loads(changes[-1].after)['entries']
        self.assertTrue(rows[0]['mandatory'])
        self.assertEqual({row['kind'] for row in rows}, {'SKILL','AGENT'})

    def test_corrupt_unselected_asset_is_not_delivered_but_not_full_integrity_pass(self):
        self.assets['bundles/part-07.json'] += b'corrupt after manifest capture'
        library = self.library()
        result = library.materialize(['specialist-python'])
        self.assertEqual(len(result['entries']), 2)
        self.assertNotIn('bundles/part-07.json', self.reads)
        self.assertEqual(result['integrity_scope'], 'SELECTED_ASSETS_ONLY_C09_ADMITS_FULL_PAYLOAD_SEPARATELY')
        with self.assertRaises(ValueError):
            library.verify_all()

    def test_duplicate_asset_records_or_changed_body_fail_even_with_recomputed_asset_pin(self):
        for mutation in ('duplicate','body'):
            self.setUp()
            key = 'bundles/part-00.json'
            data = json.loads(self.assets[key])
            if mutation == 'duplicate': data['entries'].append(copy.deepcopy(data['entries'][0]))
            else: data['entries'][0]['text'] += 'Changed content'
            self.assets[key] = encoded(data)
            self.manifest['assets'][key] = dict(digest=digest(self.assets[key]), byte_length=len(self.assets[key]))
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.library().materialize(['specialist-python'])

    def test_self_consistent_pins_cannot_hide_conflicting_original_frontmatter(self):
        for mutation in ('license','duplicate-name','description'):
            self.setUp()
            asset = 'bundles/part-00.json'
            data = json.loads(self.assets[asset])
            text = data['entries'][0]['text']
            if mutation == 'license': text = text.replace('license: MIT','license: GPL-3.0-only')
            elif mutation == 'duplicate-name': text = text.replace('name: specialist-testing','name: specialist-testing\nname: agent-other')
            else: text = text.replace('"Focused fixture"','"Different declared purpose"')
            data['entries'][0]['text'] = text
            self.rows[0].update(digest=digest(text.encode()),byte_length=len(text.encode()))
            self.assets[asset] = encoded(data)
            self.manifest['assets'][asset] = dict(digest=digest(self.assets[asset]),byte_length=len(self.assets[asset]))
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.library().materialize(['specialist-python'])


if __name__ == '__main__':
    unittest.main()
