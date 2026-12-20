"""Regressions for scoped registration, cancellation and passive local reporting."""

import contextlib
from datetime import date
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest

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
                data += event('event_msg',dict(type='task_complete'))
                path.write_text(data);paths.append(path)
            observed = report.inspect_logs(paths,log_root=root,observer=monitor,since=date(2026,12,20))
            aggregate, = observed['projects']
            self.assertEqual(aggregate['sessions'],2)
            self.assertEqual(aggregate['metrics']['total_tokens'],dict(value=None,observed=1,sessions=2))
            self.assertIn('/owned/&lt;project&gt;',report.render(observed))
            self.assertIn('UNKNOWN',report.render(observed))


if __name__ == '__main__':
    unittest.main()
