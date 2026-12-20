"""Real owned FILE/SQLite integration of the trusted host (source seam first)."""
import copy
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'tests'))
from test_bp05_scope_selection import scoped
from arexon.contracts.validation import canonical,ContractError

class LocalWorkflowTests(unittest.TestCase):
    def fixture(self):
        from arexon.cli.local import LocalWorkflow
        a,p,s,q=scoped()
        fixture=__import__('json').loads((ROOT/'docs/specification/stage-05/fixtures/valid-records.json').read_bytes())
        project=next(r for r in fixture if r['record_type']=='Project')
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);base=Path(temp.name).resolve();root=base/'source';root.mkdir();parent=base/'owned';parent.mkdir(mode=0o700)
        for source in p['catalog']['sources']:(root/source['locator']).write_bytes(s[source['record_id']])
        host=LocalWorkflow(root,parent/'state',project,a._contracts,p,a._stages,
            source_paths=[r['locator'] for r in p['catalog']['sources']],decision_scope='test:scope:v1')
        q['snapshot_digest']=host.catalog()['snapshot_digest']
        return host,p,s,q,root
    def test_actual_file_pages_state_and_cache_are_connected_without_claiming_native_use(self):
        host,p,s,q,root=self.fixture();receipt=host.prepare(q)
        for _ in range(2):
            value,_=host.run(['context','plan','--input','-'],io.BytesIO(canonical(p)))
            self.assertEqual(value['exit_code'],0)
        host.persist_task();host.persist_task()
        info=host.observations();self.assertEqual(info['storage'],'METADATA_CONFIRMED')
        self.assertEqual(info['source_acquisition'],'FILE_SAME_HANDLE_VERIFIED')
        self.assertEqual(info['client_delivery'],'UNKNOWN')
        self.assertGreater(host.performance_report()['cache']['HIT'],0)
        collected=[]
        for record in value['records']:
            if record['record_type']=='Instruction':
                for n in range(record['page_count']):
                    frame,_=host.run(['read','page','--input','-','--instruction',record['record_id'],'--ordinal',str(n),'--expected-plan',record['plan_digest']],io.BytesIO(canonical(p)))
                    self.assertEqual(frame['exit_code'],0);collected.append(frame['page']['text'].encode())
        self.assertEqual(b''.join(collected),next(iter(s.values())))
        self.assertIn('context_plan_digest',receipt)
    def test_changed_source_invalidates_cached_delivery_and_does_not_write_state(self):
        host,p,s,q,root=self.fixture();host.prepare(q)
        (root/p['catalog']['sources'][0]['locator']).write_bytes(b'changed')
        with self.assertRaises(ContractError):host.run(['context','plan','--input','-'],io.BytesIO(canonical(p)))
        with self.assertRaises(ContractError):host.persist_task()
        self.assertFalse(host.target.exists())
    def test_symlink_and_ungranted_source_do_not_get_read_or_create_state(self):
        host,p,s,q,root=self.fixture();file=root/p['catalog']['sources'][0]['locator'];raw=file.read_bytes();file.unlink();outside=root/'other';outside.write_bytes(raw);file.symlink_to(outside)
        with self.assertRaises(ContractError):host.prepare(q)
        self.assertFalse(host.target.exists())
        host,p,s,q,root=self.fixture();host._source_paths=frozenset()
        with self.assertRaises(ContractError):host.prepare(q)
        self.assertFalse(host.target.exists())
    def test_model_json_cannot_expand_operator_actions(self):
        host,p,s,q,root=self.fixture();q['permission']='ALLOW'
        with self.assertRaises(ContractError):host.prepare(q)
        self.assertFalse(host.target.exists())

    def test_bad_packet_shape_is_a_typed_error_before_source_or_state(self):
        from arexon.cli.local import LocalWorkflow
        host,p,s,q,root=self.fixture()
        for packet in ({},dict(p,task={}),dict(p,task=[])):
            with self.assertRaises(ContractError):
                LocalWorkflow(root,host.target,host.project,host.session._contracts,packet,host.session._stages,
                    source_paths=['instructions.md'],decision_scope='test')
        self.assertFalse(host.target.exists())
    def test_external_rejected_proposal_clears_observations_and_allows_fresh_prepare(self):
        host,p,s,q,root=self.fixture();host.prepare(q)
        with self.assertRaises(ContractError):host.session.propose({})
        self.assertEqual(host.observations()['source_acquisition'],'NOT_CURRENT')
        second=copy.deepcopy(q);second['revision']=2;second['parent_digest']=__import__('arexon.contracts.validation',fromlist=['identity']).identity(q)
        host.prepare(second)
        value,_=host.run(['context','plan','--input','-'],io.BytesIO(canonical(p)))
        self.assertEqual(value['exit_code'],0)

    def test_partial_metadata_failure_never_reports_not_run_or_confirmed(self):
        from unittest.mock import patch
        from arexon.state import ProjectStore
        import sqlite3
        host,p,s,q,root=self.fixture();host.prepare(q)
        with patch.object(ProjectStore,'append',side_effect=ContractError('CONFLICT')):
            with self.assertRaises(ContractError):host.persist_task()
        self.assertEqual(host.observations()['storage'],'METADATA_INCOMPLETE')
        self.assertTrue((host.target/'state.sqlite3').is_file())
        connection=sqlite3.connect(host.target/'state.sqlite3')
        try:self.assertEqual(connection.execute('SELECT count(*) FROM records').fetchone()[0],1)
        finally:connection.close()

    def test_invalid_session_or_delivery_cannot_persist_even_before_observation(self):
        for change in ('proposal','sources'):
            host,p,s,q,root=self.fixture();host.prepare(q)
            if change=='proposal':
                with self.assertRaises(ContractError):host.session.propose({})
            else:host.session.current_host().replace_sources({})
            with self.assertRaises(ContractError):host.persist_task()
            self.assertFalse(host.target.exists())
            self.assertEqual(host.observations()['source_acquisition'],'NOT_CURRENT')

if __name__=='__main__':unittest.main()
