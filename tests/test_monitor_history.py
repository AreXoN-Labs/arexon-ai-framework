"""Private history qualification with synthetic native rollouts."""
from contextlib import closing
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import sys

TOOLS=Path(__file__).resolve().parents[1]/'tools'


def load(name):
    key=importlib.util.spec_from_file_location(name,TOOLS/(name+'.py'))
    module=importlib.util.module_from_spec(key)
    sys.modules[name]=module
    key.loader.exec_module(module)
    return module


monitor,observer,history=map(load,('monitor_report','session_monitor','monitor_history'))


class HistoryTests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name).resolve()
        self.logs=self.root/'sessions'
        self.logs.mkdir()
        self.archive=self.root/'archives'
        self.archive.mkdir()
        self.project=self.root/'project'
        self.index=self.root/'history.sqlite3'

    def trace(self, number, project=None, root=None, role='user', events=(), compressed=False):
        thread='01234567-0123-4567-89ab-'+f'{number:012d}'
        root=root or self.logs
        project=self.project if project is None else project
        path=root/(f'rollout-2026-03-10T23-30-00-{thread}.jsonl'+('.zst' if compressed else ''))
        header=dict(type='session_meta',timestamp='2026-03-10T23:30:00Z',
                    payload=dict(thread_source=role,source='cli',cwd=str(project),id=thread))
        data=''.join(json.dumps(row)+'\n' for row in (header,*events)).encode()
        if compressed:
            try:
                from compression import zstd
            except ImportError:
                self.skipTest('The standard Zstandard reader is unavailable')
            data=zstd.compress(data)
        path.write_bytes(data)
        return path

    @staticmethod
    def tokens(stamp, input_count, output_count, cached=0, reasoning=0):
        usage=dict(input_tokens=input_count,cached_input_tokens=cached,output_tokens=output_count,
                   reasoning_output_tokens=reasoning,total_tokens=input_count+output_count)
        return dict(type='event_msg',timestamp=stamp,payload=dict(type='token_count',info=dict(total_token_usage=usage)))

    @staticmethod
    def finished(stamp='2026-03-11T00:20:00Z'):
        return dict(type='event_msg',timestamp=stamp,payload=dict(type='task_complete',turn_id='t1',duration_ms=104))

    def observe(self,step=0,projects=None):
        return history.inspect(self.index,projects or {'sample':str(self.project)},[self.logs,self.archive],
                               monitor,observer,step=step)

    def test_resume_replaces_projection_and_preserves_partial_utc_intervals(self):
        path=self.trace(1,events=[self.tokens('2026-03-10T23:59:00Z',10,1,2,1),
            self.tokens('2026-03-11T00:03:00Z',30,2,12,1),
            self.tokens('2026-03-11T00:04:00Z',40,4,16,2),self.finished()])
        first=self.observe(1)
        row,=first['sessions']
        self.assertEqual(row['total_tokens'],44)
        self.assertEqual(row['usage_days']['2026-03-11']['total_tokens'],12)
        self.assertEqual(row['unattributed_tokens'],32)
        self.assertEqual(self.observe(1)['source_probes'],0)
        with path.open('ab') as stream:
            for event in (self.tokens('2026-03-11T01:00:00Z',43,6,16,2),self.finished()):
                stream.write((json.dumps(event)+'\n').encode())
        second=self.observe(1)
        row,=second['sessions']
        self.assertEqual(second['source_probes'],1)
        self.assertEqual(row['total_tokens'],49)
        self.assertEqual(row['usage_days']['2026-03-11']['total_tokens'],17)
        self.assertEqual(row['unattributed_tokens'],32)
        self.assertEqual(self.index.stat().st_mode&0o777,0o600)

    def test_history_stages_archive_roles_and_duplicate_isolation(self):
        events=[self.tokens('2026-03-11T00:02:00Z',3,2),self.finished()]
        self.trace(1,events=events)
        self.trace(2,role='guardian_review',events=events,root=self.archive,compressed=True)
        self.trace(3,project=self.root/'unregistered',events=events)
        self.assertEqual(self.observe(1)['processed'],1)
        self.assertEqual(self.observe(2)['processed'],3)
        report=self.observe()
        self.assertEqual(report['available'],3)
        self.assertEqual({row['role'] for row in report['sessions']},{'root','child'})
        review=next(row for row in report['sessions'] if row['role']=='child')
        self.assertEqual(review['kind'],'codex-auto-review')
        self.assertEqual(review['usage_days'],{})
        self.trace(1,events=events,root=self.archive,compressed=True)
        report=self.observe()
        self.assertEqual(report['duplicates'],1)
        self.assertEqual([row['role'] for row in report['sessions']],['child'])
        self.assertEqual(self.observe(projects={'other':str(self.root/'unregistered')})['sessions'],[])

    def test_open_session_is_partial_and_meta_does_not_store_transcript(self):
        private='synthetic_private_transcript'
        extra=dict(type='response_item',timestamp='2026-03-11T00:04:00Z',
                   payload=dict(type='message',role='user',content=[dict(type='input_text',text=private)]))
        self.trace(1,events=[extra,self.tokens('2026-03-11T00:05:00Z',2,1)])
        output=self.observe(1)
        row,=output['sessions']
        self.assertEqual(row['status'],'PARTIAL')
        self.assertIsNone(row['total_tokens'])
        self.assertNotIn(private,self.index.read_bytes().decode('latin1'))
        self.assertEqual(self.observe(1)['source_probes'],0)
        with closing(history._connect(self.index,write=False)) as connection:
            self.assertEqual(connection.execute('PRAGMA query_only').fetchone(),(1,))

    def test_backward_time_does_not_restore_an_earlier_utc_day(self):
        events=[self.tokens('2026-03-10T23:59:00Z',10,1),
                self.tokens('2026-03-11T00:01:00Z',20,2),
                self.tokens('2026-03-10T23:58:00Z',30,3),
                self.tokens('2026-03-10T23:59:00Z',40,4),
                self.tokens('2026-03-11T00:02:00Z',45,4),
                self.tokens('2026-03-11T00:03:00Z',50,5),self.finished()]
        self.trace(1,events=events)
        row,=self.observe(1)['sessions']
        self.assertEqual(list(row['usage_days']),['2026-03-11'])
        self.assertEqual(row['usage_days']['2026-03-11']['total_tokens'],6)
        self.assertEqual(row['unattributed_tokens'],49)

    def test_malformed_index_row_is_withheld(self):
        self.trace(1,events=[self.tokens('2026-03-11T00:02:00Z',3,2),self.finished()])
        self.observe(1)
        with closing(history._connect(self.index,write=True)) as connection, connection:
            name,raw=connection.execute('SELECT location,payload FROM sources').fetchone()
            encoded=dict(json.loads(raw),private_transcript='synthetic_private_transcript')
            connection.execute('UPDATE sources SET payload=? WHERE location=?',(json.dumps(encoded),name))
        report=self.observe()
        self.assertEqual(report['sessions'],[])
        self.assertEqual(report['states']['invalid_projection'],1)
        self.assertNotIn('private_transcript',json.dumps(report))

    def test_reopened_source_must_match_the_inventoried_inode(self):
        from unittest.mock import patch

        path=self.trace(1,events=[self.tokens('2026-03-11T00:02:00Z',3,2),self.finished()])
        opens=0
        real=observer._open_beneath
        def redirect(root,relative):
            nonlocal opens
            opens+=1
            if opens==2:
                replacement=path.with_name('replacement')
                replacement.write_bytes(path.read_bytes())
                replacement.replace(path)
            return real(root,relative)
        with patch.object(observer,'_open_beneath',side_effect=redirect):
            report=self.observe(1)
        self.assertEqual(report['sessions'],[])
        self.assertEqual(report['processed'],0)
        self.assertEqual(len(self.observe(1)['sessions']),1)

    def test_unavailable_root_does_not_prune_and_unknown_state_is_redacted(self):
        self.trace(1,events=[self.tokens('2026-03-11T00:02:00Z',3,2),self.finished()],root=self.archive)
        before=self.observe(1)
        self.assertEqual(len(before['sessions']),1)
        target=self.root/'held-archive'
        self.archive.rename(target)
        missing=self.observe(1)
        self.assertEqual(missing['unavailable_roots'],1)
        with closing(history._connect(self.index,write=True)) as connection, connection:
            self.assertEqual(connection.execute('SELECT count(*) FROM sources').fetchone(),(1,))
            connection.execute('UPDATE sources SET state=?',('fixture-private-state',))
        target.rename(self.archive)
        invalid=self.observe()
        self.assertEqual(invalid['states'],{'invalid_projection':1})
        self.assertNotIn('fixture-private-state',json.dumps(invalid))
        self.assertEqual(self.observe(1)['processed'],0)
        self.assertEqual(self.observe(1)['processed'],1)

    def test_memory_result_uses_only_numeric_evidence(self):
        tool=dict(tool='arexon_memory',status='completed',result=dict(content=[dict(type='text',text='opaque')],
            _meta={observer._PERFORMANCE_META:dict(memory=dict(operation='recall_many',matches=1,stale=2,
                            elapsed=dict(secs=0,nanos=5_000_000),query='private'))}))
        row=observer._mcp_measurement(tool,None,True)
        self.assertEqual((row['memory_operation'],row['memory_matches'],row['memory_stale'],row['memory_wall_ms']),
                         ('recall_many',1,2,5))
        self.assertNotIn('private',repr(row))


if __name__=='__main__':
    unittest.main()
