"""Exercise the full passive benchmark path on inert native-shaped events."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / 'tools/lite_benchmark_intake.py'
spec = importlib.util.spec_from_file_location('lite_benchmark_intake', TOOL)
intake = importlib.util.module_from_spec(spec)
spec.loader.exec_module(intake)


class BenchmarkIntakeTests(unittest.TestCase):
    def test_scoped_plan_and_strict_quality_facts(self):
        pilot, full = (intake.plan(phase) for phase in ('pilot', 'full'))
        self.assertEqual((len(pilot['trials']), pilot['primary_sessions']), (3, 3))
        self.assertEqual((len(full['trials']), full['primary_sessions']), (21, 24))
        self.assertEqual(pilot['cases']['defect-repair'], full['cases']['defect-repair'])
        self.assertEqual(intake.grade({'fact': False}, {})['required_tests_complete'], False)
        self.assertEqual(intake.grade({'fact': False}, {'fact': 0})['items_passed'], 0)

    def test_real_parser_bindings_and_completed_root_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            case = intake.plan('pilot')['cases']['defect-repair']
            prompt, = case['stimulus']['prompts']
            logs = root / 'logs'
            logs.mkdir()
            thread = 'native-test-root'
            events = [
                ('session_meta', dict(id=thread, cwd=str(root), parent_thread_id=None,
                                      base_instructions='baseline', cli_version='test.1')),
                ('event_msg', dict(type='task_started', turn_id='turn')),
                ('turn_context', dict(turn_id='turn', cwd=str(root), model='fixture-model', effort='high',
                                      approval_policy='on-request', sandbox_policy={'type':'workspace-write'})),
                ('response_item', dict(type='message', role='user', content=[dict(
                    text='AREXON-INSTRUCTION-ACQUISITION:BEGIN synthetic instructions')])),
                ('event_msg', dict(type='user_message', turn_id='turn', message=prompt)),
                ('event_msg', dict(type='token_count', info={'total_token_usage':dict(
                    input_tokens=8, cached_input_tokens=0, output_tokens=4,
                    reasoning_output_tokens=1, total_tokens=12)})),
                ('event_msg', dict(type='task_complete', turn_id='turn')),
            ]
            trace = logs / 'native.jsonl'
            traces = ''.join(json.dumps(dict(type=k,payload=v))+'\n' for k,v in events)
            trace.write_text(traces)
            treatment = {'A': intake.pin('native'), 'B': intake.pin('ecc'), 'C': intake.pin('lite')}
            receipt = dict(attempt_id='inert-a', task_id='defect-repair', arm='A', treatment_pin=treatment['A'],
                           project_root=str(root), log_root=str(logs), treatment_verified=True, effective_settings_verified=True,
                           treatment_evidence_pin=intake.pin('independent host witness'),
                           logs=[dict(thread=thread, relative_path=trace.name)], checks=case['checks'])
            receipt_path = root/'receipts.json'
            receipt_path.write_text(json.dumps([receipt]))
            treatments_path = root/'treatments.json'
            treatments_path.write_text(json.dumps(treatment))
            argv = [sys.executable,'-I','-S','-B',str(TOOL),'--phase','pilot','--receipts',str(receipt_path),
                    '--treatments',str(treatments_path)]
            result = subprocess.run(argv, capture_output=True, check=True, text=True)
            row, = json.loads(result.stdout)['observations']
            self.assertEqual(row['status'], 'COMPLETED')
            self.assertEqual(row['metrics']['cached_input_tokens'], 0)
            self.assertEqual(row['metrics']['total_tokens'], 12)
            self.assertEqual(row['child_overlap'], 'UNKNOWN')
            self.assertIsNone(row['metrics']['wall_ns'])
            self.assertNotIn(str(root), result.stdout)
            self.assertNotIn(prompt, result.stdout)
            duplicate = dict(receipt, attempt_id='inert-b', arm='B', treatment_pin=treatment['B'])
            receipt_path.write_text(json.dumps([receipt, duplicate]))
            self.assertNotEqual(subprocess.run(argv, capture_output=True).returncode, 0)
            receipt_path.write_text(json.dumps([receipt]))
            extra = dict(type='event_msg', payload=dict(type='task_started', turn_id='unrelated'))
            extra_logs = [json.dumps(dict(type=k,payload=v)) for k,v in events]
            extra_logs.insert(1, json.dumps(extra))
            trace.write_text('\n'.join(extra_logs)+'\n')
            unmatched = subprocess.run(argv, capture_output=True, check=True, text=True)
            self.assertEqual(json.loads(unmatched.stdout)['observations'][0]['status'], 'EXECUTED_UNMATCHED')
            events[4][1]['message'] = 'another task'
            trace.write_text(''.join(json.dumps(dict(type=k,payload=v))+'\n' for k,v in events))
            self.assertNotEqual(subprocess.run(argv, capture_output=True).returncode, 0)


if __name__ == '__main__':
    unittest.main()
