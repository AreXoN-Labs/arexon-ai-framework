"""Explicit synthetic transcript persistence, never live conversation import."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from arexon.context.conversation import ConversationHistory
from arexon.contracts.validation import canonical, identity, strict_json


PROJECT='prj-'+'1'*32


def project():
    return dict(record_type='Project',schema_version='1.0',record_id=PROJECT,
        project_id=PROJECT,revision=1,created_at='2026-12-14T00:00:00.000000Z',
        name='Synthetic conversation',root_id='root-'+'1'*32,
        origin_instance_id='instance-'+'1'*32,state_schema=1,default_profile='BALANCED')


def message(key,role='USER',text='Original synthetic text.\n',call=None):
    return dict(id=key,project_id=PROJECT,role=role,text=text,mandatory=False,
                active_constraint=False,tool_call_id=call,source_pins=[])


CLIENT=dict(name='synthetic-client',version='1.0')
PIN=dict(source_id='explicit-transcript',revision=1,digest=identity('synthetic input'))


class ConversationHistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='arexon-history-',dir='/private/tmp')
        self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve()
        self.project=project();self.scope=identity('synthetic-scope')
        self.host=self.open()

    def open(self,**changes):
        args=dict(owner='history-test',permission_scope=self.scope);args.update(changes)
        return ConversationHistory(self.project,self.root,**args)

    def append(self,rows=None,**options):
        return self.host.append('stable-session',rows or [message('first')],
            provenance=PIN,client=CLIENT,**options)

    def test_exact_unicode_order_provenance_and_client_versions_survive_cold_host(self):
        rows=[message('first',text='Original café / 中文\n'),message('call','ASSISTANT',call='tool-1'),
              message('result','TOOL','Exact result\n',call='tool-1')]
        saved=self.append(rows);observed=self.open().load('stable-session',expected_digest=saved['digest'])
        self.assertEqual(observed['messages'],rows)
        self.assertEqual(observed['batches'][0]['provenance'],PIN)
        self.assertEqual(observed['batches'][0]['client'],CLIENT)
        self.assertEqual(observed['tool_sequence'],'COMPLETE')
        for key in ('grants_restored','workflow_restored','external_effects_restored'):
            self.assertFalse(observed[key])
        self.assertEqual(observed['source_freshness'],'HISTORICAL_NOT_REACQUIRED')

    def test_actual_child_process_loads_stable_id_without_ambient_session_files(self):
        self.append();script="""import json,sys
sys.path.insert(0,sys.argv[1])
from arexon.context.conversation import ConversationHistory
p=json.loads(sys.argv[2]);h=ConversationHistory(p,sys.argv[3],owner='history-test',permission_scope=sys.argv[4])
print(json.dumps(h.load('stable-session')))
"""
        run=subprocess.run([sys.executable,'-I','-S','-B','-c',script,str(Path(__file__).resolve().parents[1]/'src'),
            json.dumps(self.project),str(self.root),self.scope],capture_output=True,timeout=10)
        self.assertEqual(run.returncode,0,run.stderr)
        self.assertEqual(json.loads(run.stdout)['messages'],[message('first')])

    def test_append_preserves_old_content_and_provenance_with_new_version(self):
        saved=self.append();pin=dict(PIN,revision=2,digest=identity('new provided input'))
        self.host.append('stable-session',[message('next','ASSISTANT')],provenance=pin,
            client=dict(CLIENT,version='2'),expected_digest=saved['digest'])
        view=self.open().load('stable-session')
        self.assertEqual([x['id'] for x in view['messages']],['first','next'])
        self.assertEqual([b['provenance']['revision'] for b in view['batches']],[1,2])
        self.assertEqual([b['start'] for b in view['batches']],[0,1])

    def test_ids_are_isolated_and_escape_or_unknown_id_never_discovers_files(self):
        self.append();self.host.append('other',[message('other')],provenance=PIN,client=CLIENT)
        self.assertEqual(self.host.load('other')['messages'][0]['id'],'other')
        for name in ('../escape','/absolute','',True):
            with self.assertRaises(ValueError):self.host.load(name)
        with self.assertRaises(ValueError):self.host.load('absent')

    def test_project_owner_scope_and_copied_storage_bindings_cannot_adopt_history(self):
        self.append()
        for options in (dict(owner='other'),dict(permission_scope=identity('other'))):
            with self.assertRaises(ValueError):self.open(**options).load('stable-session')
        other=deepcopy(self.project);other['project_id']='prj-'+'2'*32
        with self.assertRaises(ValueError):ConversationHistory(other,self.root,owner='history-test',permission_scope=self.scope).load('stable-session')
        copied=self.root/'copied';copied.mkdir()
        path=self.root/self.host.filename('stable-session');(copied/path.name).write_bytes(path.read_bytes())
        with self.assertRaises(ValueError):ConversationHistory(self.project,copied,owner='history-test',permission_scope=self.scope).load('stable-session')

    def test_stale_writer_owner_edits_and_wrong_expected_digest_preserve_bytes(self):
        first=self.append();old=self.open();self.host.append('stable-session',[message('next')],provenance=PIN,client=CLIENT,expected_digest=first['digest'])
        path=self.root/self.host.filename('stable-session');before=path.read_bytes()
        with self.assertRaises(ValueError):old.append('stable-session',[message('late')],provenance=PIN,client=CLIENT,expected_digest=first['digest'])
        self.assertEqual(path.read_bytes(),before)
        with self.assertRaises(ValueError):old.load('stable-session',expected_digest=first['digest'])
        latest=self.host.load('stable-session');path.write_bytes(before+b'\n')
        with self.assertRaises(ValueError):self.host.append('stable-session',[message('late')],provenance=PIN,client=CLIENT,expected_digest=latest['digest'])
        self.assertEqual(path.read_bytes(),before+b'\n')
        path.write_bytes(b'owner edit')
        with self.assertRaises(ValueError):self.host.load('stable-session')
        self.assertEqual(path.read_bytes(),b'owner edit')

    def test_strict_json_checksum_and_rebound_id_corruption_are_denied(self):
        self.append();path=self.root/self.host.filename('stable-session');original=path.read_bytes()
        bad=[b'{"payload":{},"payload":{},"checksum":"x"}',original[:-3]]
        value=strict_json(original);value['payload']['session_id']='another';value['checksum']=identity(value['payload']);bad.append(canonical(value))
        value=strict_json(original);value['payload']['messages'][0]['text']='changed';bad.append(canonical(value))
        for raw in bad:
            path.write_bytes(raw)
            with self.assertRaises(ValueError):self.host.load('stable-session')
            self.assertEqual(path.read_bytes(),raw)

    def test_links_hardlinks_and_replaced_storage_root_are_denied(self):
        self.append();path=self.root/self.host.filename('stable-session');outside=self.root/'owner';path.rename(outside);path.symlink_to(outside)
        with self.assertRaises(ValueError):self.host.load('stable-session')
        path.unlink();path.hardlink_to(outside)
        with self.assertRaises(ValueError):self.host.load('stable-session')
        path.unlink();outside.rename(path)
        moved=self.root.with_name(self.root.name+'-old');self.root.rename(moved)
        self.root.mkdir()
        try:
            with self.assertRaises(ValueError):self.host.load('stable-session')
        finally:
            self.root.rmdir();moved.rename(self.root)

    def test_invalid_messages_duplicates_and_oversize_do_not_write(self):
        variants=[[message('x',text='x'*65537)],[message('x'),message('x')],[dict(message('x'),project_id='other')],
            [dict(message('x'),mandatory='yes')],[dict(message('x'),source_pins=[dict(PIN,revision=True)])],
            [message(str(i),text='x'*2048) for i in range(600)]]
        for rows in variants:
            with self.assertRaises(ValueError):self.append(rows)
            self.assertFalse((self.root/self.host.filename('stable-session')).exists())

    def test_pending_tool_sequence_is_historical_not_workflow_recovery(self):
        self.append([message('call','ASSISTANT',call='pending')])
        view=self.host.load('stable-session')
        self.assertEqual(view['tool_sequence'],'INCOMPLETE')
        self.assertFalse(view['workflow_restored']);self.assertFalse(view['external_effects_restored'])

    def test_repeated_append_cannot_duplicate_messages_or_create_another_operation(self):
        saved=self.append();path=self.root/self.host.filename('stable-session')
        before=path.read_bytes();metadata=set((self.root/'.arexon-operations').iterdir())
        with self.assertRaises(ValueError):self.append(expected_digest=saved['digest'])
        self.assertEqual(path.read_bytes(),before)
        self.assertEqual(set((self.root/'.arexon-operations').iterdir()),metadata)

    def test_unacknowledged_publication_is_partial_and_never_automatically_replayed(self):
        def stop(phase,path):
            if phase=='AFTER_PUBLISH':raise RuntimeError('controlled interruption')
        result=self.append(on_event=stop)
        self.assertEqual(result['status'],'PARTIAL');self.assertFalse(result['automatic_replay'])
        self.assertEqual(result['effects'],'UNKNOWN_RECONCILE_REQUIRED')
        # Loading readable transcript data does not label the write acknowledged.
        self.assertFalse(self.open().load('stable-session')['workflow_restored'])

    def test_results_are_detached_and_host_scope_mutation_is_denied(self):
        self.append();view=self.host.load('stable-session');view['messages'][0]['text']='mutated'
        self.assertEqual(self.host.load('stable-session')['messages'][0]['text'],message('first')['text'])
        self.host.permission_scope=identity('changed')
        with self.assertRaises(ValueError):self.host.load('stable-session')


if __name__=='__main__':unittest.main(verbosity=2)
