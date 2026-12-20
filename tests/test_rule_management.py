"""Rule policy invariants through the public host-supplied catalog seam."""
import hashlib
import unittest
from arexon.extensions.catalog import GuidanceCatalog
from arexon.library.rule_management import RuleManager, RuleSelectionError, detect_technologies


def fixtures(specifications):
    bodies={};rows=[];policy=[]
    for key,text,fields in specifications:
        raw=text.encode();path='guidance/rules/'+key+'.md';bodies[path]=raw
        rows.append(dict(id=key,kind='SKILL',path=path,description=key,digest='sha256:'+hashlib.sha256(raw).hexdigest(),requires=[],mandatory=False))
        policy.append(dict(id=key,level='RECOMMENDED',priority=10,languages=[],technologies=[],intents=[],requires=[],conflicts=[],source='BUNDLED') | fields)
    return GuidanceCatalog(rows,project='owned-fixture'),dict(format_version='1.0',rules=policy),bodies


class RuleManagementTests(unittest.TestCase):
    def test_scoped_mandatory_cannot_be_omitted_by_empty_model_choice(self):
        catalog,policy,bodies=fixtures([('rule-python','Required Python invariant.',{'level':'MANDATORY','languages':['python']}),('rule-css','CSS guidance.',{'level':'MANDATORY','languages':['css']})])
        manager=RuleManager(catalog,policy,bodies.__getitem__)
        result=manager.select('Repair the Python function',paths=['src/worker.py'])
        self.assertEqual(result['mandatory_ids'],['rule-python'])
        self.assertEqual(result['delivery_ids'],['rule-python'])
        self.assertEqual(result['instructions_delivered'],'NOT_RUN')

    def test_transitive_dependencies_and_mandatory_conflicts_fail_closed(self):
        catalog,policy,bodies=fixtures([('rule-root','Root.',{'level':'MANDATORY','requires':['rule-middle']}),('rule-middle','Middle.',{'requires':['rule-leaf']}),('rule-leaf','Leaf.',{}),('rule-other','Other.',{'level':'OPTIONAL','conflicts':['rule-leaf']})])
        manager=RuleManager(catalog,policy,bodies.__getitem__)
        result=manager.select('Implement a function')
        self.assertEqual(set(result['delivery_ids']),{'rule-root','rule-middle','rule-leaf'})
        with self.assertRaises(RuleSelectionError) as caught:manager.select('Implement a function',candidates=['rule-other'])
        self.assertEqual(caught.exception.diagnostics['status'],'CONFLICT')

    def test_exact_duplicate_preserves_strongest_requirement_and_dependencies(self):
        catalog,policy,bodies=fixtures([('rule-one','Identical exact content.',{'level':'MANDATORY','requires':['rule-leaf']}),('rule-two','Identical exact content.',{}),('rule-leaf','Dependency.',{})])
        result=RuleManager(catalog,policy,bodies.__getitem__).select('Work',candidates=['rule-two'])
        self.assertEqual(result['aliases']['rule-two'],'rule-one')
        self.assertEqual(set(result['delivery_ids']),{'rule-one','rule-leaf'})
        self.assertIn('rule-one',result['mandatory_ids'])
        self.assertEqual(result['duplicate_instruction_bytes_removed'],len(b'Identical exact content.'))

    def test_cache_rechecks_bytes_and_task_facts_candidates_change_identity(self):
        catalog,policy,bodies=fixtures([('rule-global','Retain this invariant.',{'level':'MANDATORY'})])
        manager=RuleManager(catalog,policy,bodies.__getitem__)
        first=manager.select('Work',paths=['x.py']);second=manager.select('Work',paths=['x.py'])
        self.assertEqual(second['cache'],'HIT');self.assertEqual(first['selection_digest'],second['selection_digest'])
        changed=manager.select('Work',paths=['x.ts']);self.assertNotEqual(first['selection_digest'],changed['selection_digest'])
        bodies['guidance/rules/rule-global.md']=b'Edited source.'
        with self.assertRaises(RuleSelectionError):manager.select('Work',paths=['x.py'])
        self.assertGreaterEqual(manager.statistics()['rejected_operations'],1)

    def test_detection_is_bounded_inert_and_uses_supplied_dependency_metadata(self):
        facts=detect_technologies('Review the API tests',paths=['src/a.tsx','Dockerfile'],manifests={'package.json':b'{"dependencies":{"react":"pinned","next":"pinned"},"scripts":{"test":"DO NOT EXECUTE"}}'})
        self.assertIn('typescript',facts['languages']);self.assertIn('react',facts['technologies']);self.assertIn('nextjs',facts['technologies']);self.assertIn('docker',facts['technologies']);self.assertIn('test',facts['intents'])
        with self.assertRaises(ValueError):detect_technologies('Work',paths=['../secret.py'])
        with self.assertRaises(ValueError):detect_technologies('Work',manifests={'package.json':b'{broken'})

    def test_unknown_language_keeps_conditional_mandatory_and_budget_never_drops_it(self):
        catalog,policy,bodies=fixtures([('rule-scoped','Mandatory unknown-language guidance.',{'level':'MANDATORY','languages':['rust']})])
        manager=RuleManager(catalog,policy,bodies.__getitem__)
        self.assertEqual(manager.select('Work')['mandatory_ids'],['rule-scoped'])
        with self.assertRaises(RuleSelectionError) as caught:manager.select('Work',max_bytes=1)
        self.assertEqual(caught.exception.diagnostics['status'],'INCOMPLETE')



class RuleBoundaryTests(unittest.TestCase):
    def test_unchanged_dependencies_still_enforce_rebound_catalog_size(self):
        import json
        from unittest.mock import patch

        fixture, policy, bodies = fixtures([('rule-test', 'Rule.', {})])
        rows = fixture.rows()
        catalog = GuidanceCatalog(rows, project='Règles "locales"')
        rebound = dict(version='guidance-catalog-v1', project=catalog.digest, entries=rows)
        rebound_size = len(json.dumps(rebound, sort_keys=True, separators=(',', ':'),
                                      ensure_ascii=False).encode('utf-8'))
        with patch('arexon.extensions.catalog._MAX_PAYLOAD_BYTES', rebound_size):
            RuleManager(catalog, policy, bodies.__getitem__)
        with patch('arexon.extensions.catalog._MAX_PAYLOAD_BYTES', rebound_size - 1):
            with self.assertRaises(ValueError):
                RuleManager(catalog, policy, bodies.__getitem__)

    def test_optional_priority_cannot_displace_mandatory_with_zero_recommendations(self):
        catalog,policy,bodies=fixtures([('rule-must','Must.',{'level':'MANDATORY','priority':0}),('rule-maybe','Maybe.',{'level':'OPTIONAL','priority':1000}),('rule-advice','Advice.',{})])
        manager=RuleManager(catalog,policy,bodies.__getitem__)
        result=manager.select('Work',max_recommended=0)
        self.assertEqual(result['selected_ids'],['rule-must'])
        self.assertIn('rule-advice',result['recommended_not_selected'])
        chosen=manager.select('Work',optional=['rule-maybe'],max_recommended=0)
        self.assertEqual(chosen['delivery_ids'],['rule-must','rule-maybe'])

    def test_invalid_missing_dependencies_cycles_and_ambiguous_types_reject(self):
        from copy import deepcopy
        catalog,policy,bodies=fixtures([('rule-first','First.',{}),('rule-next','Next.',{})])
        mutations=[lambda p:p['rules'][0].update(requires=['rule-absent']),lambda p:p['rules'][0].update(level=[]),lambda p:p['rules'][0].update(priority=True),lambda p:p['rules'][0].update(languages=['fictional']),lambda p:p['rules'][0].update(intents=['payment']),lambda p:p['rules'].append(p['rules'][0]),lambda p:(p['rules'][0].update(requires=['rule-next']),p['rules'][1].update(requires=['rule-first']))]
        for mutate in mutations:
            with self.subTest(mutation=mutations.index(mutate)):
                value=deepcopy(policy);mutate(value)
                with self.assertRaises(ValueError):RuleManager(catalog,value,bodies.__getitem__)
        manager=RuleManager(catalog,policy,bodies.__getitem__)
        with self.assertRaises(ValueError):manager.select('Work',candidates=[[]])

    def test_prerequisite_precedes_higher_priority_dependent_in_delivery(self):
        catalog,policy,bodies=fixtures([
            ('rule-parent','Parent.',{'level':'MANDATORY','priority':90,'requires':['rule-leaf']}),
            ('rule-leaf','Leaf.',{'level':'RECOMMENDED','priority':1}),
        ])
        result=RuleManager(catalog,policy,bodies.__getitem__).select('Work',max_recommended=0)
        self.assertEqual(result['mandatory_ids'],['rule-parent'])
        self.assertEqual(result['delivery_ids'],['rule-leaf','rule-parent'])

    def test_duplicate_context_budget_counts_unique_bytes_and_preserves_every_alias(self):
        catalog,policy,bodies=fixtures([('rule-first','Identical.',{'level':'MANDATORY'}),('rule-next','Identical.',{'level':'MANDATORY'})])
        result=RuleManager(catalog,policy,bodies.__getitem__).select('Work',max_bytes=len(b'Identical.'))
        self.assertEqual(result['mandatory_ids'],['rule-first','rule-next']);self.assertEqual(len(result['entries']),1)

    def test_catalog_mandatory_outside_rule_policy_is_still_required(self):
        catalog,policy,bodies=fixtures([('rule-first','Rule.',{}),('rule-next','Host required.',{})])
        rows=catalog.rows();next(row for row in rows if row['id']=='rule-next')['mandatory']=True
        policy['rules']=policy['rules'][:1]
        result=RuleManager(GuidanceCatalog(rows,project='host'),policy,bodies.__getitem__).select('Work',max_recommended=0)
        self.assertEqual(result['mandatory_ids'],['rule-next'])

    def test_dependency_file_content_change_invalidates_semantically_equal_facts(self):
        catalog,policy,bodies=fixtures([('rule-first','Rule.',{'level':'MANDATORY'})])
        manager=RuleManager(catalog,policy,bodies.__getitem__)
        first=manager.select('Work',manifests={'package.json':b'{"dependencies":{"react":"1"}}'})
        next_result=manager.select('Work',manifests={'package.json':b'{"dependencies":{"react":"2"}}'})
        self.assertNotEqual(first['selection_digest'],next_result['selection_digest']);self.assertEqual(next_result['cache'],'MISS')

    def test_measurement_distinguishes_bytes_traced_memory_and_unavailable_tokens(self):
        from arexon.performance import PerformanceMonitor
        catalog,policy,bodies=fixtures([('rule-first','Rule.',{'level':'MANDATORY'})])
        manager=RuleManager(catalog,policy,bodies.__getitem__,monitor=PerformanceMonitor(memory=True))
        manager.select('Work');report=manager.statistics()
        self.assertIsNone(report['actual_token_usage'])
        self.assertGreater(report['performance']['operations'][0]['wall_ns'],0)
        self.assertIsNotNone(report['performance']['operations'][0]['python_traced_peak_bytes'])

if __name__=='__main__':unittest.main()
