"""Local evidence checks using synthetic bytes only."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from arexon.contracts import digest
from arexon.performance import PerformanceMonitor
from arexon.performance.evaluation import (
    CaseEvaluator, LocalTrace, OfflineFixtures, privacy_scan,
)


class FixtureTests(unittest.TestCase):
    def test_exact_typed_snapshots_without_fallback(self):
        models = {'fixture-1': 'answer'}
        offline = OfflineFixtures(models=models, tools={'fixture-1': b'answer'})
        models.clear()
        self.assertEqual(offline.model('fixture-1'), 'answer')
        self.assertEqual(offline.tool('fixture-1'), b'answer')
        self.assertEqual(offline.model('fixture-1'), 'answer')
        for request in (offline.model, offline.tool):
            for key in ('fixture-2', 'live', 'shell', 'https://example.invalid', 'module.run'):
                with self.assertRaises(ValueError):
                    request(key)
            with self.assertRaises(TypeError):
                request('fixture-1', live=True)

    def test_no_execution_or_dynamic_registration(self):
        calls = []
        def action():
            calls.append(1)
        for response in (action, b'bytes', {'callback': action}, 'a' * 65537):
            with self.assertRaises(ValueError):
                OfflineFixtures(models={'fixture-1': response}, tools={})
        for key, response in (('shell', b'x'), ('pkg.main', b'x'), ('fixture-1', action)):
            with self.assertRaises(ValueError):
                OfflineFixtures(models={}, tools={key: response})
        self.assertEqual(calls, [])


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.plan = {'daily': dict(version='v1', artifacts={'context': digest(b'a\n')},
                                   checks={'effect': digest(b'written')})}
        self.evaluator = self.create()
        self.row = dict(pin=self.evaluator.case_pin('daily'), artifacts={'context': b'a\n'},
                        checks={'effect': b'written'})

    def create(self, source='src-1', environment='py-1'):
        return CaseEvaluator(self.plan, source_version=source, environment_version=environment)

    def evaluate(self, row):
        report = self.evaluator.evaluate({'daily': row})
        case = report['cases']['daily']
        self.assertEqual(report['status'] == 'PASS', case['status'] == 'PASS')
        return case

    def test_reference_snapshot_and_exact_byte_comparison(self):
        self.plan['daily']['artifacts'].clear()
        case = self.evaluate(self.row)
        self.assertEqual(case['status'], 'PASS')
        evidence = case['artifacts']['context']
        self.assertEqual(evidence['observed'], 'sha256:' + hashlib.sha256(b'a\n').hexdigest())
        self.assertEqual(evidence['expected'], evidence['observed'])
        evidence.clear()
        self.row['artifacts']['context'] = b'a\r\n'
        case = self.evaluate(self.row)
        self.assertEqual(case['status'], 'FAIL')
        self.assertEqual(case['artifacts']['context']['observed'], digest(b'a\r\n'))
        self.assertEqual(case['checks']['effect']['status'], 'PASS')

    def test_forged_receipt_and_failed_check_cannot_replace_observations(self):
        forged = json.dumps(dict(status='PASS', digest=digest(b'written'))).encode()
        self.row['status'] = 'PASS'
        for invalid, status in ((forged, 'FAIL'), (True, 'MALFORMED'), (digest(b'written'), 'MALFORMED')):
            self.row['checks']['effect'] = invalid
            self.assertEqual(self.evaluate(self.row)['status'], status)
        self.row['checks'].clear()
        self.assertEqual(self.evaluate(self.row)['status'], 'INCOMPLETE')
        self.assertNotEqual(self.evaluate(dict(status='PASS'))['status'], 'PASS')

    def test_revision_and_environment_drift(self):
        self.assertEqual(self.create().case_pin('daily'), self.row['pin'])
        for evaluator in (self.create('src-2'), self.create(environment='py-2')):
            self.assertEqual(evaluator.evaluate({'daily': self.row})['cases']['daily']['status'], 'STALE')
        self.plan['daily']['version'] = 'v2'
        self.assertNotEqual(self.create().case_pin('daily'), self.row['pin'])

    def test_non_success_outcomes_and_missing_denominator(self):
        for state in ('CANCELLED', 'INCOMPLETE', 'FAIL'):
            self.assertEqual(self.evaluate(dict(self.row, status=state))['status'], state)
        self.assertEqual(self.evaluate(RuntimeError('private message'))['status'], 'EXCEPTION')
        self.assertEqual(self.evaluate([])['status'], 'MALFORMED')
        self.plan['other'] = self.plan['daily']
        report = self.create().evaluate({'daily': self.row})
        self.assertEqual(report['status'], 'INCOMPLETE')
        self.assertEqual(report['cases']['other']['status'], 'MISSING')
        missing = report['cases']['other']['checks']['effect']
        self.assertEqual(missing['expected'], digest(b'written'))
        self.assertIsNone(missing['observed'])
        self.assertEqual(self.evaluator.evaluate({'daily': self.row}, state='CANCELLED')['status'], 'CANCELLED')
        self.assertEqual(self.evaluator.evaluate({'daily': self.row}, state='INCOMPLETE')['status'], 'INCOMPLETE')

    def test_no_vacuous_success_or_extra_unplanned_work(self):
        with self.assertRaises(ValueError):
            self.evaluator.evaluate({'unknown': self.row})
        for plan in ({}, {'x': dict(self.plan['daily'], checks={})},
                     {'x': dict(self.plan['daily'], artifacts={'file': 'PASS'})}):
            self.plan = plan
            with self.assertRaises(ValueError):
                self.create()

    def test_export_contains_no_free_text_or_canary_and_terminates_with_summary(self):
        secret = 'fixtureCanary'
        evaluator = self.create(source=secret)
        result = evaluator.export_jsonl({'daily': RuntimeError(secret + ' /home/example/file')},
                                        canaries=(secret.encode(),), state='CANCELLED')
        self.assertNotIn(secret.encode(), result)
        self.assertNotIn(b'/home/', result)
        rows = [json.loads(line) for line in result.splitlines()]
        self.assertEqual(rows[0]['status'], 'EXCEPTION')
        self.assertEqual(rows[-1]['status'], 'CANCELLED')
        self.assertIn('source_version', rows[-1])
        self.assertIn('environment_version', rows[-1])

    def test_export_rechecks_both_maps_and_fails_closed_on_residual_canary(self):
        self.row['artifacts']['context'] = b'priv-marker'
        self.row['checks']['effect'] = b'other'
        output = self.evaluator.export_jsonl({'daily': self.row}, canaries=(b'priv-marker',))
        self.assertNotIn(b'priv-marker', output)
        case, summary = map(json.loads, output.splitlines())
        self.assertEqual(summary['status'], 'FAIL')
        for field in ('artifacts', 'checks'):
            self.assertEqual(next(iter(case[field].values()))['status'], 'FAIL')
        with self.assertRaisesRegex(ValueError, '^DENIED$'):
            self.evaluator.export_jsonl({'daily': self.row}, canaries=(case['pin'].encode(),))


class TraceTests(unittest.TestCase):
    def test_performance_operation_and_dropped_cancellation(self):
        monitor = PerformanceMonitor()
        monitor.measure('task.prepare', lambda: None)
        operation = monitor.report()['operations'][0]
        trace = LocalTrace('monitor', limit=1)
        trace.record(operation['operation'], status=operation['status'], wall_ns=operation['wall_ns'])
        self.assertEqual(trace.report()['spans'][0]['wall_ns'], operation['wall_ns'])
        self.assertIsNone(trace.record('task.cancel', status='CANCELLED', wall_ns=1))
        self.assertEqual(trace.report()['status'], 'CANCELLED')
        self.assertEqual(trace.report()['dropped_spans'], 1)

    def test_correlation_capacity_drops_and_detached_local_evidence(self):
        trace = LocalTrace('daily', limit=2)
        root = trace.record('task.prepare', wall_ns=25, observed_tokens=0)
        child = trace.record('context.prepare', wall_ns=8, parent_id=root, estimated_tokens=12)
        self.assertNotEqual(child, root)
        self.assertEqual(LocalTrace('daily').record('task.prepare', wall_ns=25), root)
        self.assertIsNone(trace.record('other', wall_ns=0))
        report = trace.report()
        self.assertEqual(report['dropped_spans'], 1)
        self.assertEqual(report['status'], 'INCOMPLETE')
        self.assertEqual(report['spans'][1]['parent_id'], root)
        self.assertEqual(report['spans'][0]['observed_tokens'], 0)
        self.assertIsNone(report['spans'][1]['observed_tokens'])
        self.assertEqual(report['spans'][1]['estimated_tokens'], 12)
        report['spans'].clear()
        self.assertEqual(len(trace.report()['spans']), 2)

    def test_validation_and_partial_records(self):
        trace = LocalTrace('run')
        for bad in (dict(wall_ns=-1), dict(wall_ns=True), dict(wall_ns=1, parent_id='missing'),
                    dict(wall_ns=1, status='untrusted'), dict(wall_ns=1, observed_tokens=False)):
            with self.assertRaises(ValueError):
                trace.record('task', **bad)
        for index in range(12):
            trace.record('task.prepare', wall_ns=index)
        full = trace.export_jsonl()
        clipped = trace.export_jsonl(max_bytes=1024)
        self.assertLessEqual(len(clipped), 1024)
        self.assertTrue(clipped.endswith(b'\n'))
        rows = [json.loads(line) for line in clipped.splitlines()]
        self.assertGreater(len(rows), 1)
        self.assertEqual(rows[:-1], [json.loads(line) for line in full.splitlines()[:len(rows)-1]])
        self.assertEqual(rows[-1]['status'], 'INCOMPLETE')
        self.assertEqual(rows[-1]['omitted_records'], 13 - len(rows))
        self.assertEqual(trace.export_jsonl(), full)
        with self.assertRaises(ValueError):
            trace.export_jsonl(max_bytes=1)

    def test_privacy_findings_are_categories_only(self):
        raw = b'priv-marker /home/example/private Authorization: Bearer synthetic-only'
        result = privacy_scan(raw, canaries=(b'priv-marker',))
        self.assertEqual(result['digest'], digest(raw))
        self.assertEqual(set(result['findings']), {'CANARY', 'PATH', 'CREDENTIAL'})
        self.assertNotIn('priv-marker', str(result))
        self.assertNotIn('synthetic-only', str(result))
        self.assertEqual(privacy_scan(b'ordinary data')['findings'], [])
        trace = LocalTrace('private-label')
        trace.record('priv-marker', wall_ns=0, status='CANCELLED')
        exported = trace.export_jsonl(canaries=(b'priv-marker',))
        self.assertNotIn(b'priv-marker', exported)
        self.assertNotIn(b'private-label', exported)
        self.assertEqual(json.loads(exported.splitlines()[-1])['status'], 'CANCELLED')


if __name__ == '__main__':
    unittest.main()
