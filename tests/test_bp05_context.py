"""BP05 in-process task/bundle/instruction composition, not native integration."""
import copy
import hashlib
from contextlib import ExitStack
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from arexon.contracts.supplied import SuppliedContracts
from arexon.contracts.validation import ContractError,canonical,identity
from arexon.extensions.metadata import select_bundle
from arexon.context.plan import prepare_context
from arexon.readers.pages import scope_key,PreparedPages,TranscriptVerifier
from test_bp05_pages import context
from test_bp05_task_metadata import DOCUMENTS,task_fixture,catalog_fixture
from test_bp05_instruction import fixture as instruction_fixture


def context_fixture(contracts):
    raw,source,instruction,artifact,manifest,_=instruction_fixture()
    task,criteria,subjects=task_fixture();subjects[0]=copy.deepcopy(source)
    criteria['source_set_digest']=identity([{k:source[k] for k in ('record_id','revision','digest')}])
    subjects[1].update(digest=identity(criteria),byte_length=len(canonical(criteria)))
    catalog=catalog_fixture();catalog['sources']=[copy.deepcopy(source)]
    catalog['extensions'][0]['resources'][0].update(digest=source['digest'],byte_length=source['byte_length'])
    catalog['extensions'][0]['artifact_id']='art-'+'2'*32
    catalog['artifacts'][0].update(record_id='art-'+'2'*32,digest=identity(catalog['extensions'][0]),byte_length=len(canonical(catalog['extensions'][0])))
    artifact['record_id']='art-'+'3'*32;instruction['manifest_artifact_id']=artifact['record_id']
    bundle=select_bundle(catalog,contracts=contracts,project_id=task['project_id'],skill_ids=[],agent_ids=[catalog['agents'][0]['record_id']])
    ctx=context();ctx.update(project_id=task['project_id'],source_set_digest=criteria['source_set_digest'],bundle_digest=bundle['selection_digest'])
    key=scope_key(ctx);instruction['scope_id']=key
    items=[dict(raw=raw,instruction=instruction,artifact=artifact,manifest=manifest)]
    return dict(task=task,acceptance=criteria,subjects=subjects,catalog=catalog,instruction_inputs=items,
                contracts=contracts,context=ctx,context_id='ctx-'+'a'*32,expected_scope=key,current_scope=key,
                skill_ids=[],agent_ids=[catalog['agents'][0]['record_id']])


class ContextPreparationTests(unittest.TestCase):
    def setUp(self):self.contracts=SuppliedContracts(DOCUMENTS)
    def reject(self,fn,code=None):
        with self.assertRaises(ContractError) as caught:fn()
        if code:self.assertEqual(caught.exception.code,code)

    def test_agent_selection_resolves_skills_and_dependency_closure(self):
        catalog=catalog_fixture();base=catalog['skills'][0];extra=copy.deepcopy(base)
        extra.update(record_id='skl-'+'b'*32,name='dependent',dependencies=[base['record_id']]);catalog['skills'].append(extra)
        catalog['agents'][0]['skill_ids']=[extra['record_id']]
        result=select_bundle(catalog,contracts=self.contracts,project_id=base['project_id'],skill_ids=[],agent_ids=[catalog['agents'][0]['record_id']])
        self.assertEqual(result['selected_skill_ids'],sorted([base['record_id'],extra['record_id']]))
        self.assertEqual(result['source_ids'],base['instruction_source_ids'])
        self.assertEqual(result['execution'],'UNSUPPORTED');self.assertEqual(result['rights'],'NOT_RUN')

    def test_bundle_is_order_independent_and_returns_detached_metadata(self):
        catalog=catalog_fixture();extra=copy.deepcopy(catalog['skills'][0]);extra.update(record_id='skl-'+'b'*32,name='extra')
        catalog['skills'].append(extra)
        kwargs=dict(contracts=self.contracts,project_id=catalog['skills'][0]['project_id'],skill_ids=[catalog['skills'][0]['record_id']],agent_ids=[])
        result=select_bundle(catalog,**kwargs)
        reversed_catalog={k:list(reversed(v)) for k,v in reversed(list(catalog.items()))}
        self.assertEqual(result,select_bundle(reversed_catalog,**kwargs))
        result['source_records'][0]['locator']='changed'
        self.assertEqual(select_bundle(catalog,**kwargs)['source_records'][0]['locator'],'guide.md')

    def test_selected_foreign_resource_pins_its_actual_extension_owner(self):
        catalog=catalog_fixture();extension=copy.deepcopy(catalog['extensions'][0]);source=copy.deepcopy(catalog['sources'][0]);artifact=copy.deepcopy(catalog['artifacts'][0])
        source.update(record_id='src-'+'b'*32,locator='other.md')
        extension.update(record_id='ext-'+'b'*32,name='resource-owner',artifact_id='art-'+'b'*32,
                         provenance_source_ids=[source['record_id']])
        extension['resources'][0]['path']='other.md'
        artifact.update(record_id=extension['artifact_id'],digest=identity(extension),byte_length=len(canonical(extension)),source_ids=[source['record_id']])
        catalog['extensions'].append(extension);catalog['sources'].append(source);catalog['artifacts'].append(artifact)
        catalog['skills'][0]['instruction_source_ids']=[source['record_id']]
        result=select_bundle(catalog,contracts=self.contracts,project_id=source['project_id'],skill_ids=[catalog['skills'][0]['record_id']])
        self.assertIn(extension['record_id'],result['selected_extension_ids'])
        self.assertIn(artifact['record_id'],[r['record_id'] for r in result['pins']])

    def test_dependency_closure_is_iterative_and_disabled_dependency_rejects(self):
        catalog=catalog_fixture();first=catalog['skills'][0]
        for i in range(1,151):
            value=copy.deepcopy(first);value.update(record_id='skl-'+format(i,'032x'),name='dependency-'+str(i),dependencies=[catalog['skills'][-1]['record_id']])
            # Fixture's original numeric ID may occur in the generated range.
            value['record_id']='skl-'+format(i+10000,'032x');catalog['skills'].append(value)
        result=select_bundle(catalog,contracts=self.contracts,project_id=first['project_id'],skill_ids=[catalog['skills'][-1]['record_id']])
        self.assertEqual(len(result['selected_skill_ids']),151)
        first['activation']='DISABLED'
        self.reject(lambda:select_bundle(catalog,contracts=self.contracts,project_id=first['project_id'],skill_ids=[catalog['skills'][-1]['record_id']]),'DENIED')

    def test_selection_rejects_missing_duplicate_disabled_and_wrong_types(self):
        catalog=catalog_fixture();skill=catalog['skills'][0];kwargs=dict(contracts=self.contracts,project_id=skill['project_id'],agent_ids=[])
        for ids in ([skill['record_id']]*2,['skl-'+'f'*32],[True],'all'):
            self.reject(lambda:select_bundle(catalog,skill_ids=ids,**kwargs))
        skill['activation']='DISABLED';self.reject(lambda:select_bundle(catalog,skill_ids=[skill['record_id']],**kwargs),'DENIED')

    def test_composed_context_has_typed_records_and_unknown_observation_levels(self):
        values=context_fixture(self.contracts);result=prepare_context(**values);record=result['context_record']
        self.contracts.record(record,'ContextPlan')
        self.assertEqual(record['required_instruction_ids'],[values['instruction_inputs'][0]['instruction']['record_id']])
        self.assertEqual(record['selected_agent_ids'],values['agent_ids'])
        self.assertEqual(record['status'],'NOT_RUN');self.assertEqual(record['required_coverage'],'UNKNOWN')
        self.assertIsNone(record['native_context_limit']);self.assertIsNone(record['requested_budget'])
        self.assertEqual(result['task']['state'],'PLANNED');self.assertEqual(result['current_authority'],'NOT_ADMITTED')
        self.assertEqual(result['telemetry']['native_input_tokens'],None)
        result['context_record']['status']='PASS'
        self.assertEqual(prepare_context(**values)['context_record']['status'],'NOT_RUN')

    def test_document_and_code_tasks_share_composed_contract_and_exact_pages(self):
        for title,path,raw in (('Analyze synthetic document','analysis.md',b'Original document'),('Review synthetic code','analysis.py',b'x = 1\n')):
            values=context_fixture(self.contracts);values['task']['title']=title
            source=copy.deepcopy(values['subjects'][0]);source.update(record_id='src-'+'c'*32,locator=path,
                digest='sha256:'+hashlib.sha256(raw).hexdigest(),byte_length=len(raw))
            values['subjects'].append(source);values['task']['source_ids'].append(source['record_id'])
            values['acceptance']['checks'][0]['subject_id']=source['record_id']
            values['acceptance']['source_set_digest']=identity(sorted([{k:s[k] for k in ('record_id','revision','digest')} for s in values['subjects'] if s['record_type']=='Source'],key=lambda s:s['record_id']))
            values['subjects'][1].update(digest=identity(values['acceptance']),byte_length=len(canonical(values['acceptance'])))
            values['context']['source_set_digest']=values['acceptance']['source_set_digest'];scope=scope_key(values['context'])
            values.update(expected_scope=scope,current_scope=scope);values['instruction_inputs'][0]['instruction']['scope_id']=scope
            result=prepare_context(**values);item=values['instruction_inputs'][0]
            key=result['scope_key'];pin=item['instruction']['plan_digest']
            snapshot=PreparedPages(item['raw'],item['manifest'],expected_plan=pin,expected_scope=key,current_scope=key)
            verifier=TranscriptVerifier(item['manifest'],expected_plan=pin,expected_scope=key,current_scope=key)
            original=[]
            for page in snapshot.iter_pages(expected_plan=pin,current_scope=key):
                verifier.accept(page,current_scope=key);original.append(page['text'])
            self.assertEqual(''.join(original).encode(),item['raw'])
            self.assertEqual(verifier.finish(current_scope=key)['client_delivery'],'UNKNOWN')

    def test_context_rejects_source_bundle_and_scope_drift(self):
        for field in ('source_set_digest','bundle_digest','policy_digest','config_digest','client_digest'):
            values=context_fixture(self.contracts);values['context'][field]='sha256:'+'f'*64
            self.reject(lambda:prepare_context(**values),'DRIFT')
        values=context_fixture(self.contracts);values['subjects'][0]['locator']='other.md'
        self.reject(lambda:prepare_context(**values),'DRIFT')

    def test_missing_duplicate_or_forged_instruction_never_completes_context(self):
        values=context_fixture(self.contracts);values['instruction_inputs']=[]
        self.reject(lambda:prepare_context(**values),'INCOMPLETE')
        values=context_fixture(self.contracts);values['instruction_inputs']*=2
        self.reject(lambda:prepare_context(**values),'CONFLICT')
        for changes in (dict(program_read=True),dict(required=False),dict(client_delivery='CONFIRMED')):
            values=context_fixture(self.contracts);values['instruction_inputs'][0]['instruction'].update(changes)
            self.reject(lambda:prepare_context(**values))

    def test_artifact_id_cannot_have_different_bodies_across_composed_inputs(self):
        for target in ('task','manifest'):
            values=context_fixture(self.contracts)
            key=values['subjects'][1]['record_id'] if target=='task' else values['instruction_inputs'][0]['artifact']['record_id']
            extension=values['catalog']['extensions'][0];extension['artifact_id']=key
            values['catalog']['artifacts'][0].update(record_id=key,digest=identity(extension),byte_length=len(canonical(extension)))
            bundle=select_bundle(values['catalog'],contracts=self.contracts,project_id=values['task']['project_id'],agent_ids=values['agent_ids'])
            values['context']['bundle_digest']=bundle['selection_digest'];scope=scope_key(values['context'])
            values.update(expected_scope=scope,current_scope=scope);values['instruction_inputs'][0]['instruction']['scope_id']=scope
            self.reject(lambda:prepare_context(**values))

    def test_task_metadata_changes_invalidate_plan_without_granting_effects(self):
        values=context_fixture(self.contracts);before=prepare_context(**values)
        values['task']['title']='Different task meaning';after=prepare_context(**values)
        self.assertNotEqual(before['plan_digest'],after['plan_digest'])
        self.assertEqual(after['storage'],'NOT_RUN');self.assertEqual(after['checks'],'NOT_RUN')

    def test_required_instruction_order_is_preserved_and_optional_exclusion_explicit(self):
        values=context_fixture(self.contracts);item=copy.deepcopy(values['instruction_inputs'][0]);source=copy.deepcopy(values['subjects'][0])
        source.update(record_id='src-'+'b'*32,locator='mandatory.md');values['subjects'].append(source);values['task']['source_ids'].append(source['record_id'])
        values['acceptance']['source_set_digest']=identity(sorted([{k:s[k] for k in ('record_id','revision','digest')} for s in values['subjects'] if s['record_type']=='Source'],key=lambda s:s['record_id']))
        values['subjects'][1].update(digest=identity(values['acceptance']),byte_length=len(canonical(values['acceptance'])))
        values['context']['source_set_digest']=values['acceptance']['source_set_digest'];key=scope_key(values['context'])
        values.update(expected_scope=key,current_scope=key)
        values['instruction_inputs'][0]['instruction']['scope_id']=key
        item['manifest']['source_id']=source['record_id'];pin=identity(item['manifest'])
        item['instruction'].update(record_id='ins-'+'b'*32,source_id=source['record_id'],scope_id=key,plan_digest=pin,manifest_artifact_id='art-'+'b'*32)
        item['artifact'].update(record_id='art-'+'b'*32,digest=pin,byte_length=len(canonical(item['manifest'])),source_ids=[source['record_id']])
        values['instruction_inputs'].append(item)
        result=prepare_context(**values)
        self.assertEqual(result['context_record']['required_instruction_ids'],[i['instruction']['record_id'] for i in values['instruction_inputs']])
        values['instruction_inputs'].reverse();other=prepare_context(**values)
        self.assertNotEqual(result['plan_digest'],other['plan_digest'])
        item['instruction']['required']=False;result=prepare_context(**values)
        self.assertEqual(result['excluded_instructions'],[dict(instruction_id=item['instruction']['record_id'],reason='DECLARED_OPTIONAL_UNSELECTED')])

    def test_empty_selection_prepares_task_without_inventing_required_sources(self):
        values=context_fixture(self.contracts);values['skill_ids']=[];values['agent_ids']=[]
        values['instruction_inputs']=[]
        bundle=select_bundle(values['catalog'],contracts=self.contracts,project_id=values['task']['project_id'])
        values['context']['bundle_digest']=bundle['selection_digest'];key=scope_key(values['context']);values.update(expected_scope=key,current_scope=key)
        result=prepare_context(**values)
        self.assertEqual(result['context_record']['required_instruction_ids'],[])
        self.assertEqual(result['context_record']['required_coverage'],'UNKNOWN')

    def test_scope_and_instruction_ingress_reject_custom_callbacks_and_bad_types(self):
        class Trap(str):
            invoked=False
            def __eq__(self,other):type(self).invoked=True;raise AssertionError('Custom scope comparison executed')
        for field in ('expected_scope','current_scope'):
            values=context_fixture(self.contracts);values[field]=Trap(values[field])
            self.reject(lambda:prepare_context(**values));self.assertFalse(Trap.invoked)
        for mutate in (lambda x:x.update(raw=bytearray(x['raw'])),lambda x:x.update(extra='unknown'),lambda x:x['manifest'].update(source_revision=2)):
            values=context_fixture(self.contracts);mutate(values['instruction_inputs'][0]);self.reject(lambda:prepare_context(**values))

    def test_no_files_network_state_registry_or_subprocess_in_composition(self):
        values=context_fixture(self.contracts)
        def denied(*a,**k):raise AssertionError('Pure preparation attempted IO')
        with ExitStack() as stack:
            for target in ('builtins.open','io.open','os.open','pathlib.Path.open','socket.socket','subprocess.Popen','arexon.contracts.validation.registry'):
                stack.enter_context(patch(target,side_effect=denied))
            stack.enter_context(patch.dict(sys.modules,{'sqlite3':None,'ctypes':None}))
            prepare_context(**values)


if __name__=='__main__':unittest.main()
