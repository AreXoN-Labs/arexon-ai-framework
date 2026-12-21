"""Regressions for scoped registration, cancellation and passive local reporting."""

import contextlib
from datetime import date
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from arexon.cli import main
from arexon.cli.mcp import DEFAULT_MAX_WIRE_BYTES, tool_result
from arexon.cli.services import ProjectServices
from arexon.contracts.validation import canonical


ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT/'tools'/f'{name}.py')
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


class DailyIntegrationTests(unittest.TestCase):
    def test_optional_prepare_failure_opens_native_without_submitting_task(self):
        daily=load('daily')
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            args=['daily','--app',str(root/'app'),'--project-root',work,'codex','original task']
            for failure in (FileNotFoundError('missing runtime'), ValueError('selector integrity'), KeyError('bad settings')):
                diagnostic=io.StringIO()
                with (patch.object(sys,'argv',args), patch.object(daily,'admit',side_effect=failure),
                      patch.object(daily.subprocess,'call',return_value=9) as call,
                      contextlib.redirect_stderr(diagnostic)):
                    self.assertEqual(daily.main(),9)
                call.assert_called_once_with(['codex'],cwd=root)
                self.assertIn('without submitting the task',diagnostic.getvalue())

    def test_native_launch_error_does_not_replay_a_task(self):
        daily=load('daily')
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            args=['daily','--app',str(root),'--project-root',work,'codex','original task']
            with (patch.object(sys,'argv',args),patch.object(daily,'admit',return_value=root),
                  patch.object(daily,'auto_handoff',return_value={'prompt':'prepared task'}),
                  patch.object(daily.subprocess,'call',side_effect=OSError('launch error')) as call,
                  contextlib.redirect_stdout(io.StringIO())):
                self.assertEqual(daily.main(),1)
            call.assert_called_once_with(['codex','--','prepared task'],cwd=root)

    def test_native_client_absolute_sources_are_bound_to_the_project(self):
        bridge = load('codex_project')
        root = Path('/owned/fixture')
        self.assertEqual(bridge.support_paths(root, ['/owned/fixture/example.py']), ['example.py'])
        for values in (['/outside/example.py'], ['/owned/fixture/../other.py'],
                       ['/owned/fixture/example.py','example.py']):
            with self.assertRaises(ValueError):
                bridge.support_paths(root,values)

    def test_existing_toml_and_instructions_survive_enable_and_disable(self):
        bridge = load('codex_project')
        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve()
            subprocess.run(['git','-C',str(root),'init','-q'],check=True)
            (root/'.git/info/exclude').write_text('/.codex/config.toml\n/.codex/.arexon-operations/\n')
            (root/'nested').mkdir(); (root/'.codex').mkdir()
            (root/'AGENTS.md').write_bytes(b'owner\n')
            config = root/'.codex/config.toml'
            original = b'# Original settings\n[features]\nparallel = true'
            config.write_bytes(original)
            self.assertEqual(root, bridge.project_root(root/'nested'))
            self.assertEqual(root/'nested', bridge.project_root(root/'nested',explicit=True))
            self.assertEqual('ENABLED',bridge.configure('enable',root,app=root/'wheel',launcher=ROOT/'tools/daily.py')['registration'])
            enabled = config.read_bytes()
            self.assertTrue(enabled.startswith(original))
            self.assertNotIn(b'--memory',enabled)
            self.assertEqual('UNKNOWN',bridge.inspect_registration(root)['client_observation'])
            config.write_bytes(enabled.replace(b'parallel = true',b'parallel = false'))
            bridge.configure('disable',root)
            self.assertEqual(config.read_bytes(),original.replace(b'parallel = true',b'parallel = false'))
            self.assertEqual((root/'AGENTS.md').read_bytes(),b'owner\n')

    def test_non_owned_or_changed_registration_is_preserved(self):
        bridge = load('codex_project')
        unrelated = b'[mcp_servers.arexon_lite]\ncommand="other"\n'
        with self.assertRaises(ValueError):
            bridge._plan(unrelated,'disable',None)
        status, content = bridge._plan(None,'enable',unrelated)
        self.assertEqual(status,'ENABLED')
        with self.assertRaises(ValueError):
            bridge._plan(content.replace(b'other',b'changed'),'disable',None)
        self.assertEqual(bridge._plan(content,'disable',None),('DISABLED',None))

    def test_untracked_private_locations_need_whole_directory_exclusions(self):
        bridge = load('codex_project')
        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve()
            subprocess.run(['git','-C',str(root),'init','-q'],check=True)
            exclude = root/'.git/info/exclude'
            exclude.write_text('/.codex/config.toml\n/.codex/.arexon-operations/probe\n')
            with self.assertRaises(ValueError):
                bridge.configure('enable',root,app=root/'wheel',launcher=ROOT/'tools/daily.py')
            self.assertFalse((root/'.codex').exists())
            exclude.write_text('/.codex/config.toml\n/.codex/.arexon-operations/\n')
            with self.assertRaises(ValueError):
                bridge.configure('enable',root,app=root/'wheel',launcher=ROOT/'tools/daily.py',memory=True)
            self.assertFalse((root/'.codex').exists())

    def test_verification_interruption_tells_operator_to_inspect_effects(self):
        host = SimpleNamespace(run=lambda _: (_ for _ in ()).throw(KeyboardInterrupt()))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = main(['verify','complete','--task','tsk-'+'a'*32], verification_host=host)
        self.assertEqual(result,130)
        self.assertIn('inspect project effects',output.getvalue())

    def test_context_count_degrades_to_a_bounded_page_with_continuation(self):
        service = object.__new__(ProjectServices)
        frames = [dict(text='"'*16384, ordinal=index) for index in range(3)]
        raw = json.dumps(dict(frames=frames,task='Read pages')).encode()
        import hashlib
        digest = 'sha256:'+hashlib.sha256(raw).hexdigest()
        service._jobs = {'job':dict(digest=digest,path=Path('/fixture'),sources=[])}
        service.adapter = SimpleNamespace(read_project_bytes=lambda *_:raw)
        ctx = SimpleNamespace(check_cancelled=lambda:None)
        first = service.context(dict(job_id='job',context_digest=digest,count=3),ctx)
        self.assertGreater(first['next_offset'],0)
        self.assertLessEqual(len(canonical(tool_result(first))),DEFAULT_MAX_WIRE_BYTES-2048)
        rest = service.context(dict(job_id='job',context_digest=digest,offset=first['next_offset'],count=3),ctx)
        self.assertEqual(first['frames']+rest['frames'],frames)
        self.assertIsNone(rest['next_offset'])

    def test_rollup_excludes_children_and_preserves_unknowns(self):
        monitor, report = load('session_monitor'), load('monitor_report')
        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve()
            paths = []
            for i in (0,1,2):
                thread = f'00000000-0000-0000-0000-00000000000{i}'
                path = root/f'rollout-2026-12-20T08-00-00-{thread}.jsonl'
                meta = {'id':thread,'cwd':'/owned/<project>','parent_thread_id':'parent' if i==2 else None}
                def event(kind,payload):
                    return json.dumps(dict(type=kind,payload=payload,timestamp='2026-12-20T08:00:00Z'))+'\n'
                data = event('session_meta',meta)+event('turn_context',dict(model='fixture',effort='high'))
                if i != 1:
                    data += event('event_msg',dict(type='token_count',info=dict(total_token_usage=dict(input_tokens=6,cached_input_tokens=2,output_tokens=2,reasoning_output_tokens=1,total_tokens=8))))
                if i == 0:
                    data += event('event_msg',dict(type='task_complete',turn_id='turn-one',duration_ms=812))
                    data += event('event_msg',dict(type='turn_completed',turn_id='turn-one',duration_ms=812))
                else:
                    data += event('event_msg',dict(type='task_complete'))
                path.write_text(data);paths.append(path)
            observed = report.inspect_logs(paths,log_root=root,observer=monitor,since=date(2026,12,20))
            aggregate, = observed['projects']
            self.assertEqual(aggregate['sessions'],2)
            self.assertEqual(aggregate['metrics']['total_tokens'],dict(value=8,status='PARTIAL',observed=1,sessions=2))
            self.assertIn('/owned/&lt;project&gt;',report.render(observed))
            self.assertIn('UNKNOWN',report.render(observed))
            complete = next(row for row in observed['sessions'] if row['session'].endswith('0'))
            self.assertEqual((complete['tasks'],complete['task_wall_ms']),(1,812))
            self.assertEqual(aggregate['metrics']['tasks'],dict(value=1,status='PARTIAL',observed=1,sessions=2))
            observed['project_profiles']=[dict(project='</script><img src=x>',name='unsafe')]

            dashboard = root/'dashboard.html'
            report.write_html(dashboard, observed)
            self.assertNotIn('</script><img',dashboard.read_text())
            self.assertIn(r'\u003c/script>',dashboard.read_text())
            self.assertEqual(dashboard.stat().st_mode & 0o777, 0o600)
            observed['project_profiles'][0]['name']='Changed'
            report.write_html(dashboard, observed, refresh=True)
            self.assertIn('Changed',dashboard.read_text())
            with self.assertRaises(FileExistsError):
                report.write_html(dashboard, observed)
            unrelated = root/'unrelated.html'
            unrelated.touch(mode=0o600)
            with self.assertRaises(ValueError):
                report.write_html(unrelated, observed, refresh=True)
            self.assertEqual(unrelated.read_bytes(),b'')
            with self.assertRaises(FileExistsError):
                from unittest.mock import patch
                original_link = report.os.link
                def create_before_publish(src,dst,**kwargs):
                    dst.write_text('other writer')
                    original_link(src,dst,**kwargs)
                target = root/'concurrent.html'
                with patch.object(report.os, 'link', side_effect=create_before_publish):
                    report.write_html(target, observed, refresh=True)
            self.assertEqual(target.read_text(),'other writer')

    def test_passive_metrics_do_not_apply_benchmark_prompt_pin_limits(self):
        monitor = load('session_monitor')
        passive = monitor.SessionMonitor('fixture',metrics_only=True)
        benchmark = monitor.SessionMonitor('fixture')
        for index in range(64):
            row = json.dumps(dict(type='event_msg',payload=dict(type='user_message',message=str(index)))).encode()
            passive.accept(row)
            benchmark.accept(row)
        row = json.dumps(dict(type='event_msg',payload=dict(type='user_message',message='more'))).encode()
        passive.accept(row)
        self.assertEqual(passive.report()['user_prompt_sha256'],[])
        with self.assertRaisesRegex(ValueError,'Prompt limit'):
            benchmark.accept(row)

    def test_completed_turn_counter_preserves_partial_and_conflicting_records(self):
        monitor = load('session_monitor')
        observer = monitor.SessionMonitor('fixture')
        def completed(turn=None,duration=15):
            event = dict(type='event_msg',payload=dict(type='task_complete',turn_id=turn,duration_ms=duration))
            observer.accept(json.dumps(event).encode())
        completed('a')
        self.assertEqual(observer.report()['completed_task_wall_ms'],15)
        completed('a',16)
        self.assertEqual(observer.report()['completed_tasks'],1)
        self.assertIsNone(observer.report()['completed_task_wall_ms'])
        completed()
        self.assertIsNone(observer.report()['completed_tasks'])



if __name__ == '__main__':
    unittest.main()
