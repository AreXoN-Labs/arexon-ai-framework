"""Supplied corpus/delegation/graph/AST tests; no native or model qualification."""
import hashlib
from contextlib import ExitStack
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from arexon.context.retrieval import ProjectCorpus, python_symbols
from arexon.contracts.validation import ContractError, identity, canonical


SCOPE = identity('corpus-policy')
ACCESS = dict(project_id='demo', current_scope=SCOPE)
RAW = b'Preserve all required instructions.\nSQLite backup recovery.\nDocument formatting.\n'


def pin(raw=RAW, source_id='guide', revision=1):
    return dict(source_id=source_id, revision=revision,
                digest='sha256:' + hashlib.sha256(raw).hexdigest())


class CorpusTests(unittest.TestCase):
    def setUp(self):
        self.corpus = ProjectCorpus('demo', SCOPE)
        self.source = pin()
        self.corpus.set_source(self.source, **ACCESS)

    def chunk(self, key, start, end, **kwargs):
        return self.corpus.put_chunk(key, RAW, source=self.source,
            start_line=start, end_line=end, **kwargs, **ACCESS)

    def reject(self, action, code):
        with self.assertRaises(ContractError) as caught:
            action()
        self.assertEqual(caught.exception.code, code)

    def test_retrieval_is_cited_exact_scoped_and_explicit_about_misses(self):
        self.chunk('backup', 2, 2)
        result = self.corpus.retrieve('SQLite', permitted_ids=['backup'], **ACCESS)
        self.assertEqual(result['records'][0]['text'], 'SQLite backup recovery.\n')
        self.assertEqual(result['records'][0]['citation'], dict(source=self.source, start_line=2, end_line=2))
        self.assertEqual(result['retrieval'], 'DETERMINISTIC_LEXICAL')
        self.assertIsNone(result['answer'])
        self.assertEqual(self.corpus.retrieve('unrelated', permitted_ids=['backup'], **ACCESS)['status'], 'MISS')

    def test_delegation_keeps_active_constraints_but_excludes_irrelevant_context(self):
        self.chunk('policy', 1, 1, active_constraint=True)
        self.chunk('backup', 2, 2)
        self.chunk('format', 3, 3)
        result = self.corpus.delegate('SQLite', recipient_id='reviewer',
            permitted_ids=['policy', 'backup', 'format'], **ACCESS)
        self.assertEqual([x['record_id'] for x in result['records']], ['policy', 'backup'])
        self.assertEqual(result['recipient_id'], 'reviewer')
        self.reject(lambda:self.corpus.delegate('SQLite', recipient_id='reviewer',
            permitted_ids=['backup'], **ACCESS), 'DENIED')

    def test_digest_version_and_source_withdrawal_invalidate_cached_context(self):
        self.chunk('backup', 2, 2)
        first = self.corpus.retrieve('SQLite', permitted_ids=['backup'], **ACCESS)
        self.assertFalse(first['cache_hit'])
        self.assertTrue(self.corpus.retrieve('SQLite', permitted_ids=['backup'], **ACCESS)['cache_hit'])
        self.reject(lambda:self.corpus.put_chunk('bad', RAW+b'changed', source=self.source, **ACCESS), 'DRIFT')
        self.assertEqual(self.corpus.set_source(pin(revision=2), **ACCESS), ['backup'])
        result = self.corpus.retrieve('SQLite', permitted_ids=['backup'], **ACCESS)
        self.assertEqual(result['status'], 'MISS')
        self.assertFalse(result['cache_hit'])
        self.reject(lambda:self.chunk('backup', 2, 2), 'DRIFT')
        self.corpus.put_chunk('backup', RAW, source=pin(revision=2), start_line=2, end_line=2, **ACCESS)
        self.assertEqual(self.corpus.withdraw_source('guide', **ACCESS), ['backup'])
        self.assertEqual(self.corpus.retrieve('SQLite', permitted_ids=['backup'], **ACCESS)['records'], [])

    def test_current_recipient_filter_is_rechecked_on_cache_hit(self):
        self.chunk('backup', 2, 2)
        self.chunk('format', 3, 3)
        self.corpus.retrieve('SQLite', permitted_ids=['backup'], **ACCESS)
        result = self.corpus.retrieve('SQLite', permitted_ids=['format'], **ACCESS)
        self.assertTrue(result['cache_hit'])
        self.assertEqual(result['status'], 'MISS')
        self.assertEqual(result['records'], [])
        self.assertNotIn('backup', canonical(result).decode())

    def test_constraints_and_required_records_cannot_be_dropped_by_budget_or_limit(self):
        self.chunk('policy', 1, 1, mandatory=True)
        self.chunk('backup', 2, 2)
        result = self.corpus.retrieve('SQLite', permitted_ids=['policy','backup'], limit=1, **ACCESS)
        self.assertEqual([x['record_id'] for x in result['records']], ['policy','backup'])
        self.reject(lambda:self.corpus.retrieve('SQLite', permitted_ids=['policy','backup'],
            max_bytes=200, **ACCESS), 'INCOMPLETE')
        self.reject(lambda:self.corpus.retrieve('SQLite', permitted_ids=['policy','backup'],
            required_ids=['missing'], **ACCESS), 'INCOMPLETE')
        result = self.corpus.retrieve('unknown', permitted_ids=['policy'], **ACCESS)
        self.assertTrue(result['query_miss'])
        self.assertEqual([x['record_id'] for x in result['records']], ['policy'])

    def test_optional_budget_truncation_is_explicit_and_never_exceeds_exact_bytes(self):
        self.chunk('a', 2, 2)
        self.chunk('b', 2, 2)
        full = self.corpus.retrieve('SQLite', permitted_ids=['a','b'], **ACCESS)
        one = self.corpus.retrieve('SQLite', permitted_ids=['a'], **ACCESS)
        budget = len(canonical(one)) + 10
        result = self.corpus.retrieve('SQLite', permitted_ids=['a','b'], max_bytes=budget, **ACCESS)
        self.assertEqual(len(result['records']), 1)
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(result['omitted_optional'], 1)
        self.assertLessEqual(len(canonical(result)), budget)
        self.assertGreater(len(canonical(full)), budget)

    def test_secrets_and_cross_project_scope_are_denied_without_side_effects(self):
        self.reject(lambda:self.chunk('secret', 2, 2, sensitivity='SECRET'), 'DENIED')
        self.assertEqual(self.corpus.retrieve('SQLite', permitted_ids=['secret'], **ACCESS)['status'], 'MISS')
        self.chunk('backup', 2, 2)
        for access in (dict(project_id='other',current_scope=SCOPE),
                       dict(project_id='demo',current_scope=identity('other'))):
            for operation in (lambda:self.corpus.retrieve('SQLite',permitted_ids=['backup'],**access),
                              lambda:self.corpus.graph(permitted_ids=[],**access),
                              lambda:self.corpus.delete('backup',**access),
                              lambda:self.corpus.set_source(self.source,**access),
                              lambda:self.corpus.put_entity('node','Node',sources=[self.source],**access)):
                self.reject(operation,'DENIED')

    def test_graph_provenance_versions_and_transitive_deletion(self):
        self.chunk('backup',2,2)
        self.corpus.put_entity('database','SQLite database',sources=[],parents=['backup'],**ACCESS)
        self.corpus.put_entity('copy','Backup copy',sources=[self.source],**ACCESS)
        self.corpus.put_relation('edge','database','backed-by','copy',**ACCESS)
        self.corpus.put_entity('derived','Derived observation',sources=[],parents=['edge'],**ACCESS)
        all_ids=['backup','database','copy','edge','derived']
        graph=self.corpus.graph(permitted_ids=all_ids,**ACCESS)
        self.assertEqual(graph['relations'][0]['sources'],[self.source])
        self.assertEqual(graph['relations'][0]['parents'],['copy','database'])
        self.assertEqual(graph['relations'][0]['link_trust'],'UNVERIFIED')
        self.assertEqual(self.corpus.delete('database',**ACCESS),['database','derived','edge'])
        graph=self.corpus.graph(permitted_ids=all_ids,**ACCESS)
        self.assertEqual([x['record_id'] for x in graph['entities']],['copy'])
        self.assertEqual(graph['relations'],[])

    def test_graph_filters_endpoint_and_parent_visibility_and_returns_detached_data(self):
        self.chunk('backup',2,2)
        self.corpus.put_entity('database','SQLite',sources=[],parents=['backup'],**ACCESS)
        self.corpus.put_entity('copy','Copy',sources=[self.source],**ACCESS)
        self.corpus.put_relation('edge','database','backed-by','copy',**ACCESS)
        hidden=self.corpus.graph(permitted_ids=['database','copy','edge'],**ACCESS)
        self.assertEqual([x['record_id'] for x in hidden['entities']],['copy'])
        self.assertEqual(hidden['relations'],[])
        shown=self.corpus.graph(permitted_ids=['backup','database','copy','edge'],**ACCESS)
        shown['entities'][0]['sources'][0]['revision']=999
        fresh=self.corpus.graph(permitted_ids=['backup','database','copy','edge'],**ACCESS)
        self.assertEqual(fresh['entities'][0]['sources'][0]['revision'],1)

    def test_graph_filter_checks_transitive_provenance_dependencies(self):
        self.chunk('backup',2,2)
        self.corpus.put_entity('parent','SQLite fact',sources=[],parents=['backup'],**ACCESS)
        self.corpus.put_entity('child','Derived SQLite fact',sources=[],parents=['parent'],**ACCESS)
        hidden=self.corpus.graph(permitted_ids=['parent','child'],**ACCESS)
        self.assertEqual(hidden['entities'],[])
        visible=self.corpus.graph(permitted_ids=['backup','parent','child'],**ACCESS)
        self.assertEqual([x['record_id'] for x in visible['entities']],['child','parent'])

    def test_graph_version_change_invalidates_edges_even_when_label_does_not_change(self):
        self.corpus.put_entity('a','Same',sources=[self.source],**ACCESS)
        self.corpus.put_entity('b','Other',sources=[self.source],**ACCESS)
        self.corpus.put_relation('edge','a','related','b',**ACCESS)
        removed=self.corpus.put_entity('a','Same',sources=[self.source],version=2,**ACCESS)
        self.assertEqual(removed,['edge'])
        self.reject(lambda:self.corpus.put_entity('a','Changed',sources=[self.source],version=2,**ACCESS),'CONFLICT')
        self.reject(lambda:self.corpus.put_entity('a','Changed',sources=[self.source],version=1,**ACCESS),'CONFLICT')
        self.assertEqual(self.corpus.graph(permitted_ids=['a','b','edge'],**ACCESS)['relations'],[])

    def test_derived_entity_cannot_change_parent_at_same_version_or_form_cycle(self):
        self.chunk('backup',2,2)
        self.chunk('format',3,3)
        self.corpus.put_entity('a','Observation',sources=[],parents=['backup'],**ACCESS)
        self.reject(lambda:self.corpus.put_entity('a','Observation',sources=[],parents=['format'],**ACCESS),'CONFLICT')
        self.corpus.put_entity('b','Derived',sources=[],parents=['a'],**ACCESS)
        self.reject(lambda:self.corpus.put_entity('a','Observation',sources=[],parents=['b'],version=2,**ACCESS),'CONFLICT')

    def test_deleting_source_invalidates_graph_and_derived_records(self):
        self.corpus.put_entity('a','Observation',sources=[self.source],**ACCESS)
        self.corpus.put_entity('b','Derived',sources=[],parents=['a'],**ACCESS)
        self.assertEqual(self.corpus.withdraw_source('guide',**ACCESS),['a','b'])
        self.assertEqual(self.corpus.graph(permitted_ids=['a','b'],**ACCESS)['entities'],[])

    def test_citation_ranges_types_limits_and_binary_inputs_are_explicit(self):
        for start,end in ((0,1),(3,2),(1,4),(True,1)):
            self.reject(lambda:self.chunk('bad',start,end),'INVALID_INPUT')
        for raw in (b'\xff',b'hello\x00world'):
            source=pin(raw)
            self.corpus.set_source(source,**ACCESS)
            self.reject(lambda:self.corpus.put_chunk('bad',raw,source=source,**ACCESS),'UNSUPPORTED')
        self.reject(lambda:self.corpus.retrieve('query',permitted_ids=['a','a'],**ACCESS),'CONFLICT')
        for limit in (True,0,257):
            self.reject(lambda:self.corpus.retrieve('query',permitted_ids=[],limit=limit,**ACCESS),'INVALID_INPUT')
        self.reject(lambda:self.corpus.graph(permitted_ids=[],max_bytes=1,**ACCESS),'INCOMPLETE')

    def test_capacity_rejection_preserves_existing_corpus_and_default_limit_adapts(self):
        corpus=ProjectCorpus('demo',SCOPE,max_records=1,max_sources=1)
        corpus.set_source(self.source,**ACCESS)
        corpus.put_chunk('backup',RAW,source=self.source,start_line=2,end_line=2,**ACCESS)
        self.reject(lambda:corpus.put_chunk('extra',RAW,source=self.source,
            start_line=3,end_line=3,**ACCESS),'INCOMPLETE')
        self.assertEqual(len(corpus.retrieve('SQLite',permitted_ids=['backup'],**ACCESS)['records']),1)
        stats=corpus.statistics(**ACCESS)
        self.assertEqual(stats['entries'],1)
        self.assertEqual(stats['kinds'],{'CHUNK':1,'ENTITY':0,'RELATION':0})

    def test_stable_ranking_and_detached_exports(self):
        self.chunk('b',2,2)
        self.chunk('a',2,2)
        result=self.corpus.retrieve('SQLite',permitted_ids=['b','a'],**ACCESS)
        self.assertEqual([x['record_id'] for x in result['records']],['a','b'])
        result['records'][0]['citation']['source']['revision']=99
        self.assertEqual(self.corpus.retrieve('SQLite',permitted_ids=['a'],**ACCESS)['records'][0]['citation']['source']['revision'],1)

    def test_no_io_registry_network_or_subprocess(self):
        def denied(*args,**kwargs):raise AssertionError('Pure retrieval attempted IO')
        with ExitStack() as stack:
            for target in ('builtins.open','io.open','os.open','pathlib.Path.open','socket.socket',
                           'subprocess.Popen','arexon.contracts.validation.registry'):
                stack.enter_context(patch(target,side_effect=denied))
            self.chunk('backup',2,2)
            self.corpus.delegate('SQLite',recipient_id='reviewer',permitted_ids=['backup'],**ACCESS)
            self.corpus.put_entity('entity','SQLite',sources=[self.source],**ACCESS)
            self.corpus.graph(permitted_ids=['entity'],**ACCESS)
            python_symbols(b'def work(): pass\n',source=pin(b'def work(): pass\n'))


class PythonSymbolTests(unittest.TestCase):
    def test_symbols_have_source_version_qualified_names_and_deterministic_ranking(self):
        raw=b'class Store:\n    async def backup_database(self):\n        return 1\n\ndef other():\n    pass\n'
        result=python_symbols(raw,source=pin(raw),query='backup')
        self.assertEqual(result['status'],'READY')
        self.assertEqual([x['name'] for x in result['symbols']],['Store.backup_database'])
        self.assertEqual(result['symbols'][0]['start_line'],2)
        self.assertEqual(result['symbols'][0]['citation']['source'],pin(raw))
        self.assertEqual(result['execution'],'NOT_RUN')
        self.assertEqual(python_symbols(raw,source=pin(raw),query='backup'),result)

    def test_unsupported_invalid_missing_and_truncated_symbols_are_distinct(self):
        for raw,kwargs,status in ((b'abc',dict(language='rust'),'UNSUPPORTED'),
                                  (b'\x00',{},'UNSUPPORTED'),(b'\xff',{},'UNSUPPORTED'),
                                  (b'def broken(',{},'INVALID'),(b'x=1\n',{},'MISS')):
            self.assertEqual(python_symbols(raw,source=pin(raw),**kwargs)['status'],status)
        raw=b'def a(): pass\ndef b(): pass\n'
        limited=python_symbols(raw,source=pin(raw),max_symbols=1)
        self.assertTrue(limited['truncated'])
        self.assertEqual(limited['status'],'PARTIAL')
        self.assertEqual([x['name'] for x in limited['symbols']],['a'])
        nodes=python_symbols(raw,source=pin(raw),max_nodes=1)
        self.assertEqual(nodes['status'],'INCOMPLETE')
        self.assertEqual(nodes['symbols'],[])

    def test_drift_bounds_and_code_are_never_executed(self):
        raw=b'raise RuntimeError("never execute")\ndef safe(): pass\n'
        self.assertEqual(python_symbols(raw,source=pin(raw))['symbols'][0]['name'],'safe')
        with self.assertRaises(ContractError) as caught:python_symbols(raw,source=pin())
        self.assertEqual(caught.exception.code,'DRIFT')
        with self.assertRaises(ContractError):python_symbols(raw,source=pin(raw),max_symbols=True)
        with self.assertRaises(ContractError):python_symbols(raw,source=pin(raw),max_bytes=1)


if __name__ == '__main__':
    unittest.main()
