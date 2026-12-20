"""Independent-role coverage and mandatory-source preservation in supplied selection."""
import copy
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests')]
import test_bp05_recommendation as recommendation_fixtures
from arexon.workflows.matching import MetadataMatcher
from arexon.contracts.validation import identity
from arexon.contracts.validation import ContractError,canonical
from arexon.workflows.intents import evidence

class IntentCoverageTests(unittest.TestCase):
    def fixture(self):
        v,p,s=recommendation_fixtures.RecommendationTests().fixture();a=p['catalog']['skills'][0]
        a.update(name='api-helper',description='FastAPI endpoint implementation and pytest testing')
        b=copy.deepcopy(a);b.update(record_id='skl-'+'e'*32,name='test-helper',description='Python pytest testing and fixture strategy')
        p['catalog']['skills'].append(b)
        profile=dict(format_version='2.0',rules=[],capabilities=[dict(record_id=a['record_id'],metadata_digest=identity(a),roles=['implementation'],domains=['fastapi']),dict(record_id=b['record_id'],metadata_digest=identity(b),roles=['testing'],domains=['python'])])
        return v,p,s,profile

    def test_independent_intents_keep_both_procedures_despite_shared_vocabulary_and_source(self):
        v,p,_,profile=self.fixture();index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        result=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='Build a FastAPI route and validate it with pytest.',skill_limit=1,agent_limit=0)]))
        self.assertEqual(set(result['requirements']['skill_ids']),{r['record_id'] for r in p['catalog']['skills']})
        self.assertEqual(len(result['bundle']['source_ids']),1)
        self.assertEqual(set(result['stages'][0]['intent_facets']),{'implementation','testing'})

    def test_agent_guidance_also_covers_distinct_purposes_before_optional_budget(self):
        v,p,_,profile=self.fixture();a=p['catalog']['agents'][0];b=copy.deepcopy(a)
        a.update(name='api-specialist',role='FastAPI endpoint implementation');b.update(record_id='agt-'+'e'*32,name='test-specialist',role='Python pytest testing');p['catalog']['agents'].append(b)
        profile['capabilities'] += [dict(record_id=a['record_id'],metadata_digest=identity(a),roles=['implementation'],domains=['fastapi']),dict(record_id=b['record_id'],metadata_digest=identity(b),roles=['testing'],domains=['python'])]
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        result=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='Build a FastAPI route and use pytest tests.',skill_limit=1,agent_limit=1)]))
        self.assertEqual(set(result['requirements']['agent_ids']),{a['record_id'],b['record_id']})
        self.assertEqual(result['authority'],'NOT_ADMITTED')

    def test_extended_inert_index_metadata_keeps_existing_record_limits(self):
        v,p,_,profile=self.fixture();agent=p['catalog']['agents'][0]
        profile['format_version']='2.1'
        profile['capabilities'].append(dict(record_id=agent['record_id'],metadata_digest=identity(agent),roles=['testing'],domains=['python'],index_text='Review boundary cases for a Python pytest pipeline.'))
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        result=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='Python pytest boundary cases',skill_limit=1,agent_limit=1)]))
        self.assertIn(agent['record_id'],result['requirements']['agent_ids'])
        self.assertLessEqual(len(agent['role']),256)

    def test_generic_multi_role_agent_does_not_replace_a_requested_primary_security_review(self):
        v,p,_,profile=self.fixture();profile['format_version']='2.1';a=p['catalog']['agents'][0];b=copy.deepcopy(a)
        a.update(name='python-helper',role='Python implementation and incidental security advice');b.update(record_id='agt-'+'e'*32,name='security-specialist',role='Security vulnerability audit');p['catalog']['agents'].append(b)
        profile['capabilities'] += [dict(record_id=a['record_id'],metadata_digest=identity(a),roles=['implementation','security'],primary_roles=['implementation'],domains=['python']),dict(record_id=b['record_id'],metadata_digest=identity(b),roles=['security'],primary_roles=['security'],domains=[])]
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        result=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='Implement a Python function; audit credentials for vulnerabilities.',skill_limit=1,agent_limit=1)]))
        self.assertEqual(set(result['requirements']['agent_ids']),{a['record_id'],b['record_id']})

    def test_action_and_subject_are_distinct_from_background_nouns_and_future_work(self):
        cases=[('The build failed; diagnose the compiler error.',{'debugging'}),('Write failing-first pytest tests before implementing a change.',{'testing'}),('Evaluate reproducible ML dataset contracts.',{'data-analysis'}),('Define Ports and Adapters boundaries then record alternatives in an ADR.',{'architecture','decision-recording'})]
        for text,expected in cases:
            with self.subTest(text=text):self.assertEqual(set(evidence(text)['roles']),expected)
        self.assertNotIn('node',evidence('Write a TypeScript utility function.')['domains'])
        self.assertEqual(evidence('Write an architecture decision record comparing alternatives.')['roles'],['decision-recording'])

    def test_explicit_mandatory_root_does_not_bypass_disabled_transitive_prerequisite(self):
        v,p,_,profile=self.fixture();a,b=p['catalog']['skills'];a['dependencies']=[b['record_id']];b['activation']='DISABLED'
        for cap in profile['capabilities']:
            record=next(r for r in p['catalog']['skills'] if r['record_id']==cap['record_id']);cap['metadata_digest']=identity(record)
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        with self.assertRaises(ContractError):index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='Quartz zephyr.',skill_limit=1,agent_limit=0,required_skill_ids=[a['record_id']])]))

    def test_independent_clause_purposes_survive_local_precedence_and_distinct_stacks(self):
        facts=evidence('Specify acceptance criteria; then plan the implementation.')
        self.assertEqual(set(facts['roles']),{'requirements','planning'})
        facts=evidence('Design Ports and Adapters; then implement a Python adapter.')
        self.assertEqual(set(facts['roles']),{'architecture','implementation'})
        facts=evidence('Build a React widget; then build a Go HTTP service.')
        units=[u for u in facts['obligations'] if u['role']=='implementation']
        self.assertEqual(len(units),2)
        self.assertNotEqual(units[0]['domains'],units[1]['domains'])

    def test_two_stack_obligations_require_both_roots_under_one_caller_stage(self):
        v,p,_,profile=self.fixture();a,b=p['catalog']['skills']
        a.update(name='react-component',description='React component UI implementation');b.update(name='go-service',description='Go HTTP service implementation')
        profile['capabilities']=[dict(record_id=a['record_id'],metadata_digest=identity(a),roles=['implementation'],domains=['react']),dict(record_id=b['record_id'],metadata_digest=identity(b),roles=['implementation'],domains=['go'])]
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        result=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='original',text='Build a React widget; then build a Go HTTP service.',skill_limit=1,agent_limit=0)]))
        self.assertEqual(len(result['stages']),1);self.assertEqual(result['stages'][0]['stage_id'],'original')
        self.assertEqual(set(result['requirements']['skill_ids']),{a['record_id'],b['record_id']})

    def test_stack_implicit_testing_clause_inherits_positive_scope_without_activating_negated_stack(self):
        v,p,_,profile=self.fixture();a,b=p['catalog']['skills']
        a.update(name='react-component',description='React component UI implementation');b.update(name='react-tests',description='React component regression testing')
        profile['rules']=[dict(record_id=b['record_id'],metadata_digest=identity(b),any_groups=[['react']])]
        profile['capabilities']=[dict(record_id=a['record_id'],metadata_digest=identity(a),roles=['implementation'],domains=['react']),dict(record_id=b['record_id'],metadata_digest=identity(b),roles=['testing'],domains=['react'])]
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        result=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='No Django changes; build a React widget then add regression tests.',skill_limit=1,agent_limit=0)]))
        self.assertEqual(set(result['requirements']['skill_ids']),{a['record_id'],b['record_id']})
        self.assertIn('node',evidence('Build a Next.js endpoint.')['domains'])
        with self.assertRaises(ContractError):evidence('; '.join(['Build a route']*65))

    def test_negated_technology_does_not_authorize_selection_but_next_clause_survives(self):
        facts=evidence('No Django changes; instead build a FastAPI route and add pytest tests.')
        self.assertNotIn('django',facts['domains']);self.assertIn('fastapi',facts['domains']);self.assertIn('testing',facts['roles'])

    def test_explicit_typescript_is_not_node_and_react_language_qualifies_one_artifact(self):
        standalone=evidence('Build a TypeScript utility function.')
        self.assertIn('typescript',standalone['domains']);self.assertNotIn('node',standalone['domains'])
        typed_react=evidence('Build a TypeScript React component.')
        self.assertEqual(len([u for u in typed_react['obligations'] if u['role']=='implementation']),1)
        separate=evidence('Build a React component; build a TypeScript utility.')
        self.assertEqual(len([u for u in separate['obligations'] if u['role']=='implementation']),2)

    def test_react_typescript_qualifier_preserves_javascript_parent_for_following_tests(self):
        facts=evidence('Implement a React component in TypeScript; add JavaScript unit tests.')
        unit=next(u for u in facts['obligations'] if u['role']=='testing')
        self.assertIn('react',unit['domains']);self.assertIn('typescript',unit['domains']);self.assertIn('javascript',unit['domains'])
        v,p,_,profile=self.fixture();a,b=p['catalog']['skills']
        a.update(name='react-component',description='React implementation');b.update(name='react-test-suite',description='React unit testing')
        profile['rules']=[dict(record_id=b['record_id'],metadata_digest=identity(b),any_groups=[['react']])]
        profile['capabilities']=[dict(record_id=a['record_id'],metadata_digest=identity(a),roles=['implementation'],domains=['react']),dict(record_id=b['record_id'],metadata_digest=identity(b),roles=['testing'],domains=['react'])]
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        result=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='Implement a React component in TypeScript; add JavaScript unit tests.',skill_limit=1,agent_limit=0)]))
        self.assertEqual(set(result['requirements']['skill_ids']),{a['record_id'],b['record_id']})

    def test_profile21_index_and_primary_fields_are_closed_and_versioned(self):
        v,p,_,profile=self.fixture();profile['capabilities'][0]['index_text']='Text metadata only'
        with self.assertRaises(ContractError):MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        profile['format_version']='2.1';profile['capabilities'][0]['primary_roles']=['unknown-purpose']
        with self.assertRaises(ContractError):MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        profile['capabilities'][0]['primary_roles']=['implementation'];profile['capabilities'][0]['index_text']='x'*4097
        with self.assertRaises(ContractError):MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)

    def test_explicit_mandatory_roots_survive_irrelevant_query_and_indirect_dependencies(self):
        v,p,_,profile=self.fixture();a,b=p['catalog']['skills'];c=copy.deepcopy(b);c.update(record_id='skl-'+'d'*32,name='indirect-helper');p['catalog']['skills'].append(c)
        a['dependencies']=[b['record_id']];b['dependencies']=[c['record_id']]
        profile['capabilities'][0]['metadata_digest']=identity(a)
        profile['capabilities'][1]['metadata_digest']=identity(b)
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        stage=dict(stage_id='one',text='Quartz zephyr.',skill_limit=1,agent_limit=0,required_skill_ids=[a['record_id']],required_source_ids=[p['catalog']['sources'][0]['record_id']])
        rec=index.recommend(dict(format_version='1.0',stages=[stage]))
        self.assertEqual(set(rec['bundle']['selected_skill_ids']),{a['record_id'],b['record_id'],c['record_id']})
        self.assertEqual(rec['mandatory_source_ids'],stage['required_source_ids'])
        self.assertEqual(rec['stages'][0]['selection_status'],'REVIEW_REQUIRED')
        stage['required_skill_ids']=['skl-'+'f'*32]
        with self.assertRaises(ContractError):index.recommend(dict(format_version='1.0',stages=[stage]))

    def test_ambiguity_expands_only_bounded_candidates_and_never_claims_probability(self):
        v,p,_,profile=self.fixture();a,b=p['catalog']['skills'];b.update(name=a['name']+'-copy',description=a['description'])
        profile['capabilities']=[dict(record_id=r['record_id'],metadata_digest=identity(r),roles=['implementation'],domains=[]) for r in p['catalog']['skills']]
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        rec=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='Build a FastAPI endpoint.',skill_limit=1,agent_limit=0)]))
        self.assertEqual(len(rec['requirements']['skill_ids']),2)
        self.assertEqual(rec['stages'][0]['selection_status'],'REVIEW_REQUIRED')
        self.assertIsNone(rec['stages'][0]['coverage'][0]['calibrated_probability'])

    def test_engine_identity_ignores_file_paths_but_detects_policy_and_executable_changes(self):
        import arexon.workflows.matching as matching
        from unittest.mock import patch
        code=matching._terms.__code__
        self.assertEqual(matching._code_data(code),matching._code_data(code.replace(co_filename='/different/source.py',co_firstlineno=9000)))
        old=matching.selection_identity()
        with patch.object(matching,'SELECTOR_VERSION','next-reviewed-policy'):
            self.assertNotEqual(old,matching.selection_identity())
        with patch.object(matching,'_terms',lambda text:[]):self.assertNotEqual(old,matching.selection_identity())
        self.assertEqual(old,matching.selection_identity())

    def test_engine_pin_tracks_actual_origin_helper_not_a_stale_imported_alias(self):
        from unittest.mock import patch
        import arexon.workflows.matching as matching
        import arexon.workflows.intents as intents
        old=matching.selection_identity()
        with patch.object(intents,'clause_evidence',lambda text:dict(roles=[],domains={},positive_text=text,recognized_steps=1)):
            self.assertEqual(intents.evidence('Build a FastAPI route.')['roles'],[])
            self.assertNotEqual(old,matching.selection_identity())

    def test_ambient_framework_children_stay_distinct_and_parent_testing_inherits_child(self):
        facts=evidence('Build a FastAPI endpoint; build a Django view; add tests.')
        units=[u for u in facts['obligations'] if u['role']=='testing']
        self.assertEqual(len(units),2)
        self.assertTrue(any('fastapi' in u['domains'] and 'django' not in u['domains'] for u in units))
        self.assertTrue(any('django' in u['domains'] and 'fastapi' not in u['domains'] for u in units))
        facts=evidence('Build a Django view; then add pytest tests.')
        units=[u for u in facts['obligations'] if u['role']=='testing']
        self.assertEqual(len(units),1);self.assertIn('django',units[0]['domains'])

    def test_inherited_specific_framework_selects_its_testing_over_generic_parent(self):
        v,p,_,profile=self.fixture();a,b=p['catalog']['skills'];c=copy.deepcopy(b);c.update(record_id='skl-'+'c'*32,name='generic-pytest-helper',description='Generic Python pytest test helpers')
        a.update(name='django-views',description='Build Django application views');b.update(name='django-tests',description='Django application pytest test strategy');p['catalog']['skills'].append(c)
        profile['rules']=[dict(record_id=b['record_id'],metadata_digest=identity(b),any_groups=[['django']])]
        profile['capabilities']=[dict(record_id=r['record_id'],metadata_digest=identity(r),roles=[role],domains=[domain]) for r,role,domain in ((a,'implementation','django'),(b,'testing','django'),(c,'testing','python'))]
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        result=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='Build a Django view; then add pytest tests.',skill_limit=1,agent_limit=0)]))
        self.assertEqual(set(result['requirements']['skill_ids']),{a['record_id'],b['record_id']})

    def test_multiple_framework_children_preserve_both_testing_roots(self):
        v,p,_,profile=self.fixture();prototype=p['catalog']['skills'][0];p['catalog']['skills']=[];profile['capabilities']=[]
        p['catalog']['agents'][0]['skill_ids']=[]
        for i,(name,domain,role) in enumerate((('fastapi-endpoint','fastapi','implementation'),('django-view','django','implementation'),('fastapi-tests','fastapi','testing'),('django-tests','django','testing'))):
            record=copy.deepcopy(prototype);record.update(record_id='skl-'+str(i+1)*32,name=name,description=name+' '+role)
            p['catalog']['skills'].append(record);profile['capabilities'].append(dict(record_id=record['record_id'],metadata_digest=identity(record),roles=[role],domains=[domain]))
        index=MetadataMatcher(p['catalog'],contracts=v['contracts'],project_id=p['task']['project_id'],applicability=profile)
        result=index.recommend(dict(format_version='1.0',stages=[dict(stage_id='one',text='Build a FastAPI endpoint; build a Django view; add tests.',skill_limit=1,agent_limit=0)]))
        self.assertEqual(len(result['requirements']['skill_ids']),4)
        self.assertEqual(result['stages'][0]['selection_status'],'REVIEW_REQUIRED')

    def test_prepared_cache_and_index_invalidate_when_selector_changes(self):
        import io
        from unittest.mock import patch
        import arexon.workflows.matching as matching
        from arexon.cli.workflow import WorkflowHost
        from arexon.cli import result_for
        v,p,s,profile=self.fixture();agent=p['catalog']['agents'][0]['record_id'];source=p['catalog']['sources'][0]['record_id']
        p['format_version']='2.0';p['requirements']=dict(format_version='2.0',intent=dict(format_version='1.0',stages=[dict(stage_id='one',text='Use pytest tests for Python.',skill_limit=1,agent_limit=1)]),agent_sources={agent:[source]},applicability=profile)
        host=WorkflowHost(v['contracts'],s,project_id=p['task']['project_id'])
        def prepare():
            result,_=result_for(['context','plan','--input','-'],None,workflow_host=host,workflow_stream=io.BytesIO(canonical(p)))
            self.assertEqual(result['exit_code'],0);return host.client_metadata()
        before=prepare();self.assertEqual(before['plan_digest'],prepare()['plan_digest'])
        with patch.object(matching,'SELECTOR_VERSION','next-reviewed-policy'):
            after=prepare();self.assertNotEqual(before['plan_digest'],after['plan_digest'])
            self.assertEqual(before['sources'],after['sources'])
        counters=host.performance_report()['cache'];self.assertEqual(counters['INDEX_MISS'],2);self.assertEqual(counters['SELECTOR_CHANGED'],1)

    def test_current_getters_refuse_stale_selector_but_retained_packet_is_historical(self):
        import io
        from unittest.mock import patch
        import arexon.workflows.matching as matching
        from arexon.cli.workflow import WorkflowHost
        from arexon.cli import result_for
        v,p,s= recommendation_fixtures.RecommendationTests().fixture()
        host=WorkflowHost(v['contracts'],s,project_id=p['task']['project_id'])
        result,_=result_for(['context','plan','--input','-'],None,workflow_host=host,workflow_stream=io.BytesIO(canonical(p)));self.assertEqual(result['exit_code'],0)
        meta=host.client_metadata();packet=host.client_packet(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])
        with patch.object(matching,'SELECTOR_VERSION','next-reviewed-policy'):
            with self.assertRaises(ContractError):host.client_metadata()
            with self.assertRaises(ContractError):host.client_packet(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])
            self.assertEqual(packet.metadata()['plan_digest'],meta['plan_digest'])

    def test_metadata_only_recommendation_getter_also_refuses_changed_selector(self):
        import io
        from unittest.mock import patch
        import arexon.workflows.matching as matching
        from arexon.cli.workflow import WorkflowHost
        from arexon.cli import result_for
        v,p,_,profile=self.fixture();agent=p['catalog']['agents'][0]['record_id'];source=p['catalog']['sources'][0]['record_id']
        p['format_version']='2.0';p['requirements']=dict(format_version='2.0',intent=dict(format_version='1.0',stages=[dict(stage_id='one',text='Use pytest tests for Python.',skill_limit=1,agent_limit=1)]),agent_sources={agent:[source]},applicability=profile)
        host=WorkflowHost(v['contracts'],{},project_id=p['task']['project_id'])
        result,_=result_for(['context','recommend','--input','-'],None,workflow_host=host,workflow_stream=io.BytesIO(canonical(p)));self.assertEqual(result['exit_code'],0)
        self.assertTrue(host.recommendation_metadata()['stages'])
        with patch.object(matching,'SELECTOR_VERSION','next-reviewed-policy'):
            with self.assertRaises(ContractError):host.recommendation_metadata()

    def test_client_projection_keeps_full_request_pin_and_only_selected_advisory_bindings(self):
        import io
        from arexon.cli.workflow import WorkflowHost
        from arexon.cli import result_for
        v,p,s,profile=self.fixture();agent=p['catalog']['agents'][0]['record_id'];source=p['catalog']['sources'][0]['record_id']
        unused=copy.deepcopy(p['catalog']['agents'][0]);unused.update(record_id='agt-'+'f'*32,name='unrelated-role',role='Unrelated weather research');p['catalog']['agents'].append(unused)
        p['format_version']='2.0';p['requirements']=dict(format_version='2.0',intent=dict(format_version='1.0',stages=[dict(stage_id='one',text='Use pytest tests for Python.',skill_limit=1,agent_limit=1)]),agent_sources={agent:[source],unused['record_id']:[source]},applicability=profile)
        host=WorkflowHost(v['contracts'],s,project_id=p['task']['project_id'])
        def prepare():
            result,_=result_for(['context','plan','--input','-'],None,workflow_host=host,workflow_stream=io.BytesIO(canonical(p)))
            self.assertEqual(result['exit_code'],0);return host.client_metadata()
        before=prepare();self.assertNotIn('applicability',before['selection']['requirements'])
        self.assertNotIn(unused['record_id'],before['selection']['requirements']['agent_sources'])
        self.assertEqual(before['selection']['request_digest'],identity(p))
        self.assertEqual(before['selection']['requirements_digest'],identity(p['requirements']))
        profile['capabilities'][0]['domains']=['go'];changed=prepare()
        self.assertNotEqual(before['plan_digest'],changed['plan_digest']);self.assertEqual(before['sources'],changed['sources'])
        p['requirements']['agent_sources'].pop(unused['record_id']);changed_binding=prepare()
        self.assertNotEqual(changed['plan_digest'],changed_binding['plan_digest']);self.assertEqual(changed['sources'],changed_binding['sources'])

    def test_criterion_metrics_canonicalize_dependency_alternatives_and_match_one_to_one(self):
        from arexon.performance.matching import canonical_groups,match_required,metrics
        self.assertEqual(canonical_groups([['a'],['a','b'],['a']]),[frozenset(['a'])])
        groups=canonical_groups([['a','b'],['a','c']])
        self.assertEqual(len(match_required({'a','b'},groups)),2)
        self.assertEqual(len(match_required({'a'},groups)),1)
        values=metrics(4,1,2,3)
        self.assertEqual(values['precision_allowed']['value'],'0.750000000000')
        self.assertEqual(values['recall_required_groups']['value'],'0.666666666667')
        self.assertEqual(values['mixed_f1']['value'],'0.705882352941')
        self.assertEqual(metrics(0,0,0,0)['mixed_f1']['value'],'1.000000000000')
        self.assertEqual(metrics(0,0,0,1)['mixed_f1']['value'],'0.000000000000')

    def test_explicit_mandatory_source_is_loaded_even_without_skill_reference(self):
        import io
        from arexon.cli.workflow import WorkflowHost
        from arexon.cli import result_for
        v,p,s,profile=self.fixture();original=p['catalog']['sources'][0];extra=copy.deepcopy(original)
        extra.update(record_id='src-'+'f'*32,locator='supplied/required-note.txt')
        p['catalog']['sources'].append(extra);p['subjects'].append(extra);p['task']['source_ids'].append(extra['record_id'])
        extension=p['catalog']['extensions'][0];resource=copy.deepcopy(extension['resources'][0]);resource['path']=extra['locator'];extension['resources'].append(resource)
        owner_artifact=next(a for a in p['catalog']['artifacts'] if a['record_id']==extension['artifact_id'])
        owner_artifact.update(digest=identity(extension),byte_length=len(canonical(extension)))
        owner_artifact['source_ids'].append(extra['record_id'])
        p['acceptance']['source_set_digest']=identity(sorted([{k:r[k] for k in ('record_id','revision','digest')} for r in p['subjects'] if r['record_type']=='Source'],key=lambda r:r['record_id']))
        p['subjects'][1].update(digest=identity(p['acceptance']),byte_length=len(canonical(p['acceptance'])))
        descriptor=copy.deepcopy(p['instructions'][0]);descriptor.update(source_id=extra['record_id'],instruction_id='ins-'+'f'*32,artifact_id='art-'+'f'*32,mandatory=False);p['instructions'].append(descriptor)
        agent=p['catalog']['agents'][0]['record_id'];p['format_version']='2.0'
        stage=dict(stage_id='one',text='Use pytest tests for Python.',skill_limit=1,agent_limit=1,required_source_ids=[extra['record_id']])
        p['requirements']=dict(format_version='2.0',intent=dict(format_version='1.0',stages=[stage]),agent_sources={agent:[original['record_id']]},applicability=profile)
        s[extra['record_id']]=s[original['record_id']];host=WorkflowHost(v['contracts'],s,project_id=p['task']['project_id'])
        def call():return result_for(['context','plan','--input','-'],None,workflow_host=host,workflow_stream=io.BytesIO(canonical(p)))[0]
        self.assertEqual(call()['exit_code'],0)
        self.assertIn(extra['record_id'],{r['source_id'] for r in host.client_metadata()['sources']})
        del s[extra['record_id']];host.replace_sources(s)
        self.assertNotEqual(call()['exit_code'],0)

if __name__=='__main__':unittest.main()
