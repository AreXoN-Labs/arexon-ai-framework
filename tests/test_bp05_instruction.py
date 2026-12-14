"""Pure supplied Instruction/Source/manifest preview edges, not observed FILE IO."""
import copy
import hashlib
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from arexon.contracts.validation import ContractError,canonical,identity
from arexon.contracts.supplied import SuppliedContracts
from arexon.readers.pages import plan_bytes,scope_key
from arexon.readers.instruction import validate_instruction_preview
from test_bp05_task_metadata import DOCUMENTS,EXAMPLES
from test_bp05_pages import context


def fixture():
    raw=('Original synthetic instruction.\r\nZażółć🙂'*60).encode()
    source=copy.deepcopy(EXAMPLES['Source']);source.update(locator='guide.md',digest='sha256:'+hashlib.sha256(raw).hexdigest(),byte_length=len(raw))
    manifest=plan_bytes(raw,source_id=source['record_id'],source_revision=source['revision'],page_bytes=1024)
    instruction=copy.deepcopy(EXAMPLES['Instruction']);instruction.update(page_bytes=1024,page_count=len(manifest['pages']),plan_digest=identity(manifest))
    artifact=copy.deepcopy(EXAMPLES['Artifact']);artifact.update(digest=identity(manifest),byte_length=len(canonical(manifest)),media_type='application/json')
    ctx=context();ctx['project_id']=source['project_id'];ctx['source_set_digest']=identity([{k:source[k] for k in ('record_id','revision','digest')}])
    instruction['scope_id']=scope_key(ctx)
    return raw,source,instruction,artifact,manifest,scope_key(ctx)


class InstructionPreviewTests(unittest.TestCase):
    def setUp(self):self.contracts=SuppliedContracts(DOCUMENTS)
    def call(self,values):
        raw,source,instruction,artifact,manifest,key=values
        return validate_instruction_preview(raw,source,instruction,artifact,manifest,contracts=self.contracts,
            expected_scope=key,current_scope=key)
    def reject(self,values):
        with self.assertRaises(ContractError):self.call(values)

    def test_exact_record_edges_remain_proposals_and_do_not_claim_source_delivery(self):
        values=fixture();result=self.call(values)
        self.assertEqual(result['preview_status'],'VALID_SUPPLIED_METADATA_AND_BYTES')
        self.assertEqual(result['instruction']['program_read'],False)
        self.assertEqual(result['source_acquisition'],'NOT_RUN')
        self.assertEqual(result['client_delivery'],'UNKNOWN')
        self.assertEqual(result['authority'],'NOT_ADMITTED')
        self.assertEqual(result['storage'],'NOT_RUN')
        result['instruction']['emitted_count']=99
        self.assertEqual(self.call(values)['instruction']['emitted_count'],0)

    def test_rejects_mismatched_source_artifact_instruction_and_manifest(self):
        mutations=[lambda v:v[1].update(revision=2),lambda v:v[1].update(digest='sha256:'+'0'*64),
            lambda v:v[1].update(byte_length=1),lambda v:v[1].update(project_id='prj-'+'f'*32),
            lambda v:v[1].update(locator='../escape'),lambda v:v[1].update(source_kind='REMOTE_REFERENCE'),
            lambda v:v[2].update(scope_id='stale-scope'),lambda v:v[3].update(project_id='prj-'+'f'*32),
            lambda v:v[2].update(source_id='src-'+'f'*32),lambda v:v[2].update(page_count=1),
            lambda v:v[3].update(digest='sha256:'+'0'*64),lambda v:v[3].update(byte_length=1),
            lambda v:v[3].update(source_ids=[]),lambda v:v[3].update(record_id='art-'+'f'*32),
            lambda v:v[3].update(retention='EXPLICIT_CONTENT_SNAPSHOT'),lambda v:v[4]['pages'][0].update(offset=1)]
        for mutate in mutations:
            with self.subTest(mutation=mutate):
                values=list(fixture());mutate(values);self.reject(values)

    def test_rejects_imported_authority_or_delivery_and_needs_current_scope(self):
        for changes in [dict(program_read=True),dict(emitted_count=1),dict(client_delivery='CONFIRMED'),
                        dict(active_coverage='COMPLETE_IN_SCOPE'),dict(application='OBSERVED_CASES'),
                        dict(authority_role='HOST'),dict(authority_observation_id='adp-'+'1'*32)]:
            values=list(fixture());values[2].update(changes);self.reject(values)
        raw,source,instruction,artifact,manifest,key=fixture()
        altered=list(fixture());altered[0]=b'';self.reject(altered)
        altered=list(fixture());altered[0]=b'x'+altered[0][1:];self.reject(altered)
        with self.assertRaises(ContractError):validate_instruction_preview(raw,source,instruction,artifact,manifest,
            contracts=self.contracts,expected_scope=key,current_scope='sha256:'+'f'*64)

    def test_binding_does_not_read_write_or_discover_files(self):
        values=fixture()
        with patch('builtins.open',side_effect=AssertionError('IO')),patch('io.open',side_effect=AssertionError('IO')),\
             patch('os.open',side_effect=AssertionError('IO')),patch('arexon.contracts.validation.registry',side_effect=AssertionError('registry')):
            self.call(values)


if __name__=='__main__':unittest.main()
