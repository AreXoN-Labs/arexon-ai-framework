"""Synthetic supplied-record authoring; no FILE/state/CLI/native qualification."""
import copy
import builtins
import io
import socket
import subprocess
from contextlib import ExitStack
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from arexon.contracts.validation import ContractError,canonical,identity
from arexon.contracts.supplied import SuppliedContracts
from arexon.workflows.task import prepare_task,prepare_request
from arexon.extensions.metadata import validate_catalog

DOCUMENTS={name:(ROOT/'src/arexon/contracts'/name).read_bytes() for name in
           ('contracts.schema.json','acceptance-plan.schema.json','reader-manifest.schema.json')}
EXAMPLES={r['record_type']:r for r in json.loads((ROOT/'docs/specification/stage-05/fixtures/valid-records.json').read_bytes())}


def task_fixture(title='Analyze original synthetic document',path='guide.md'):
    source=copy.deepcopy(EXAMPLES['Source']);source['locator']=path
    task=copy.deepcopy(EXAMPLES['Task']);task['title']=title
    plan=json.loads((ROOT/'docs/specification/stage-05/fixtures/acceptance-plan.json').read_bytes())
    plan['source_set_digest']=identity([{k:source[k] for k in ('record_id','revision','digest')}])
    artifact=copy.deepcopy(EXAMPLES['Artifact']);artifact.update(digest=identity(plan),byte_length=len(canonical(plan)),media_type='application/json')
    return task,plan,[source,artifact]


def catalog_fixture():
    source=copy.deepcopy(EXAMPLES['Source']);source['locator']='guide.md'
    extension=copy.deepcopy(EXAMPLES['Extension']);extension['resources']=[dict(path='guide.md',digest=source['digest'],byte_length=source['byte_length'],kind='GUIDANCE')]
    artifact=copy.deepcopy(EXAMPLES['Artifact']);artifact.update(digest=identity(extension),byte_length=len(canonical(extension)),media_type='application/json')
    return dict(extensions=[extension],artifacts=[artifact],skills=[copy.deepcopy(EXAMPLES['Skill'])],
                agents=[copy.deepcopy(EXAMPLES['Agent'])],sources=[source])


class TaskMetadataTests(unittest.TestCase):
    def setUp(self):self.contracts=SuppliedContracts(DOCUMENTS)
    def reject(self,fn,code=None):
        with self.assertRaises(ContractError) as caught:fn()
        if code:self.assertEqual(caught.exception.code,code)

    def test_code_and_document_use_same_preparation_contract(self):
        for title,path in [('Analyze original synthetic document','guide.md'),('Inspect synthetic code','example.py')]:
            task,plan,subjects=task_fixture(title,path)
            response,prepared=prepare_request(['task','prepare','--input','-','--criteria','-'],canonical(task),canonical(plan),subjects,
                contracts=self.contracts,request_id='op-'+'a'*32,project_id=task['project_id'],created_at=task['created_at'])
            self.assertEqual(response['exit_code'],0)
            self.assertEqual(prepared['checks'],'NOT_RUN')
            self.assertEqual(response['record_refs'],[task['record_id'],task['acceptance_artifact_id']])
            self.assertEqual(prepare_task(task,plan,subjects,contracts=self.contracts),prepared)

    def test_catalog_declared_metadata_is_valid_without_admission(self):
        catalog=catalog_fixture();result=validate_catalog(catalog,contracts=self.contracts,project_id=EXAMPLES['Project']['record_id'])
        self.assertEqual(result['metadata_status'],'PASS')
        self.assertEqual(result['rights'],'NOT_RUN')
        self.assertEqual(result['execution'],'UNSUPPORTED')

    def test_pinned_schemas_reject_missing_changed_and_other_versions(self):
        invalid=dict(DOCUMENTS);invalid.pop('reader-manifest.schema.json');self.reject(lambda:SuppliedContracts(invalid))
        invalid=dict(DOCUMENTS);invalid['contracts.schema.json']+=b' ';self.reject(lambda:SuppliedContracts(invalid),'DRIFT')
        invalid=dict(DOCUMENTS);invalid['contracts.schema.json']=bytearray(invalid['contracts.schema.json']);self.reject(lambda:SuppliedContracts(invalid),'DRIFT')
        task,plan,subjects=task_fixture();task['schema_version']='2.0'
        self.reject(lambda:prepare_task(task,plan,subjects,contracts=self.contracts),'UNSUPPORTED')
        self.reject(lambda:self.contracts.record({},'unknown'),'UNSUPPORTED')
        self.reject(lambda:self.contracts.sidecar(plan,'Unknown'),'UNSUPPORTED')

    def test_returned_records_and_input_schema_dicts_do_not_alias(self):
        docs=dict(DOCUMENTS);checker=SuppliedContracts(docs);docs.clear()
        original=copy.deepcopy(EXAMPLES['Skill']);out=checker.record(original,'Skill')
        out['name']='changed';self.assertEqual(original['name'],'fixture-research')
        self.assertEqual(checker.record(original,'Skill')['name'],'fixture-research')

    def test_task_preparation_deterministic_source_order_and_unknown_checks(self):
        task,plan,subjects=task_fixture()
        first=prepare_task(task,plan,subjects,contracts=self.contracts)
        self.assertEqual(first,prepare_task(task,plan,list(reversed(subjects)),contracts=self.contracts))
        self.assertEqual(first['current_authority'],'NOT_ADMITTED')
        self.assertEqual(first['source_observation'],'NOT_RUN')
        self.assertEqual(first['task_correctness'],'NOT_RUN')
        for field in ('state','source_ids','acceptance_ids'):
            self.assertEqual(first['task'][field],task[field])

    def test_task_rejects_self_cycles_duplicate_edges_and_two_source_cycles(self):
        for duplicate in (False,True):
            task,plan,subjects=task_fixture();source=subjects[0]
            source['parent_source_ids']=[source['record_id']]*(2 if duplicate else 1)
            self.reject(lambda:prepare_task(task,plan,subjects,contracts=self.contracts),'CONFLICT')
        task,plan,subjects=task_fixture();second=copy.deepcopy(subjects[0]);second['record_id']='src-'+'b'*32
        subjects[0]['parent_source_ids']=[second['record_id']];second['parent_source_ids']=[subjects[0]['record_id']]
        subjects.append(second);task['source_ids'].append(second['record_id'])
        plan['source_set_digest']=identity(sorted([{k:s[k] for k in ('record_id','revision','digest')} for s in subjects if s['record_type']=='Source'],key=lambda s:s['record_id']))
        subjects[1].update(digest=identity(plan),byte_length=len(canonical(plan)))
        self.reject(lambda:prepare_task(task,plan,subjects,contracts=self.contracts),'CONFLICT')

    def test_task_rejects_imported_authority_state_and_prerequisite_claims(self):
        for field,value in [('state','VERIFIED'),('revision',2),('prerequisite_ids',['tsk-'+'a'*32])]:
            task,plan,subjects=task_fixture();task[field]=value
            self.reject(lambda:prepare_task(task,plan,subjects,contracts=self.contracts))
        task,plan,subjects=task_fixture();task['owner']['assurance']='LOCAL_OPERATOR_ATTESTED'
        self.reject(lambda:prepare_task(task,plan,subjects,contracts=self.contracts),'DENIED')
        for field,value in [('source_kind','REMOTE_REFERENCE'),('locator','../escape'),('retention','EXPLICIT_CONTENT_SNAPSHOT')]:
            task,plan,subjects=task_fixture();subjects[0][field]=value
            self.reject(lambda:prepare_task(task,plan,subjects,contracts=self.contracts))

    def test_task_rejects_missing_duplicate_cross_project_and_drifted_bindings(self):
        for mutate in (lambda t,p,s:s.pop(),lambda t,p,s:s.append(copy.deepcopy(s[0])),
                       lambda t,p,s:s[0].update(project_id='prj-'+'f'*32),
                       lambda t,p,s:p.update(source_set_digest='sha256:'+'0'*64),
                       lambda t,p,s:p['checks'][0].update(subject_revision=2),
                       lambda t,p,s:s[1].update(digest='sha256:'+'0'*64),
                       lambda t,p,s:t.update(acceptance_ids=['missing']),
                       lambda t,p,s:t.update(source_ids=[s[0]['record_id'],s[0]['record_id']])):
            task,plan,subjects=task_fixture();mutate(task,plan,subjects)
            self.reject(lambda:prepare_task(task,plan,subjects,contracts=self.contracts))

    def test_request_denies_unknown_duplicate_flags_paths_and_actions(self):
        task,plan,subjects=task_fixture();valid=['task','prepare','--input','-','--criteria','-']
        cases=[valid+['--unknown','secret-canary'],valid+['--input','-'],
               ['task','prepare','--input','private-path','--criteria','-'],valid+['--apply'],
               ['task','run'],valid[:-1]]
        for args in cases:
            result,prepared=prepare_request(args,canonical(task),canonical(plan),subjects,
                contracts=self.contracts,request_id='op-'+'a'*32,project_id=task['project_id'],created_at=task['created_at'])
            self.assertNotEqual(result['exit_code'],0)
            self.assertIsNone(prepared)
            self.assertNotIn('secret-canary',canonical(result).decode())
            self.assertNotIn('private-path',canonical(result).decode())
            self.assertEqual(result['record_refs'],[])

    def test_request_errors_have_bound_evidence_digest_and_no_fake_success(self):
        task,plan,subjects=task_fixture()
        for raw in (b'{"state":"PLANNED","state":"VERIFIED"}',b'{bad',b'{}'):
            result,prepared=prepare_request(['task','prepare','--input','-','--criteria','-'],raw,canonical(plan),subjects,
                contracts=self.contracts,request_id='op-'+'a'*32,project_id=task['project_id'],created_at=task['created_at'])
            self.assertNotEqual(result['exit_code'],0)
            self.assertEqual(result['data_digest'],identity({k:result[k] for k in ('records','page','next_cursor')}))
            self.contracts.record(result,'OperationEnvelope')

    def test_catalog_rejects_bad_names_paths_license_provenance_schema_and_aliases(self):
        mutations=[lambda c:c['skills'][0].update(name='Bad Name'),
                   lambda c:c['extensions'][0]['resources'][0].update(path='../escape'),
                   lambda c:c['extensions'][0].update(license_expression=''),
                   lambda c:c['extensions'][0].update(provenance_source_ids=[]),
                   lambda c:c['extensions'][0].update(provenance_source_ids=['src-'+'f'*32]),
                   lambda c:c['extensions'][0].update(compatible_contract_major=2),
                   lambda c:c['sources'][0].update(digest='sha256:'+'0'*64),
                   lambda c:c['skills'][0].update(activation='ACTIVE'),
                   lambda c:c['agents'][0].update(launch_state='RUNNING'),
                   lambda c:c['skills'][0].update(dependencies=[c['skills'][0]['record_id']]),
                   lambda c:c['sources'][0].update(parent_source_ids=[c['sources'][0]['record_id']]),
                   lambda c:c['skills'].append(dict(c['skills'][0],record_id='skl-'+'a'*32))]
        for mutate in mutations:
            catalog=catalog_fixture();mutate(catalog)
            self.reject(lambda:validate_catalog(catalog,contracts=self.contracts,project_id=EXAMPLES['Project']['record_id']))

    def test_catalog_declared_actions_never_grant_execution_or_legal_clearance(self):
        catalog=catalog_fixture();catalog['skills'][0]['requested_actions']=['execution.launch','publication.send']
        result=validate_catalog(catalog,contracts=self.contracts,project_id=EXAMPLES['Project']['record_id'])
        self.assertEqual(result['execution'],'UNSUPPORTED');self.assertEqual(result['rights'],'NOT_RUN')
        self.assertEqual(result['provenance'],'DECLARED_NOT_VERIFIED');self.assertEqual(result['task_correctness'],'NOT_RUN')
        catalog['skills'][0]['requested_actions']=['grant-anything']
        self.reject(lambda:validate_catalog(catalog,contracts=self.contracts,project_id=EXAMPLES['Project']['record_id']))

    def test_supplied_kernels_need_no_registry_files_network_database_or_process(self):
        task,plan,subjects=task_fixture();catalog=catalog_fixture()
        def denied(*a,**k):raise AssertionError('Authoring metadata attempted IO')
        with ExitStack() as stack:
            for target in ('builtins.open','io.open','os.open','pathlib.Path.open','socket.socket','subprocess.Popen',
                           'arexon.contracts.validation.registry'):
                stack.enter_context(patch(target,side_effect=denied))
            stack.enter_context(patch.dict(sys.modules,{'sqlite3':None,'ctypes':None}))
            contracts=SuppliedContracts(DOCUMENTS)
            prepare_task(task,plan,subjects,contracts=contracts)
            validate_catalog(catalog,contracts=contracts,project_id=task['project_id'])

    def test_custom_key_callbacks_rejected_before_execution(self):
        class Trap(str):
            armed=False
            invoked=False
            __hash__=str.__hash__
            def __eq__(self,other):
                if self.armed:type(self).invoked=True;raise AssertionError('Custom key executed')
                return str.__eq__(self,other)
        docs=dict(DOCUMENTS);value=docs.pop('contracts.schema.json');docs[Trap('contracts.schema.json')]=value
        Trap.armed=True;self.reject(lambda:SuppliedContracts(docs));self.assertFalse(Trap.invoked)
        catalog=catalog_fixture();value=catalog.pop('skills');Trap.armed=False;catalog[Trap('skills')]=value;Trap.armed=True
        self.reject(lambda:validate_catalog(catalog,contracts=self.contracts,project_id=EXAMPLES['Project']['record_id']))
        self.assertFalse(Trap.invoked)
        class BadBytes(bytes):
            invoked=False
            def decode(self,*a,**k):type(self).invoked=True;raise AssertionError('Custom decode executed')
        task,plan,subjects=task_fixture()
        result,_=prepare_request(['task','prepare','--input','-','--criteria','-'],BadBytes(b'{}'),canonical(plan),subjects,
            contracts=self.contracts,request_id='op-'+'a'*32,project_id=task['project_id'],created_at=task['created_at'])
        self.assertNotEqual(result['exit_code'],0);self.assertFalse(BadBytes.invoked)


if __name__=='__main__':unittest.main()
