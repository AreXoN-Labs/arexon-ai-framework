"""Bounded trusted in-process workflows; no native or durable replay claims."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from arexon.workflows.engine import (
    Cancellation, RetryableFailure, WorkItem, WorkResult, WorkflowEngine, WorkflowError,
)


def item(key='build', **kwargs):
    return WorkItem(key, 'author', 'work', acceptance=('tests',), **kwargs)


def result(body=b'original', checks=None):
    return WorkResult(body, {'tests': True} if checks is None else checks)


class WorkflowEngineTests(unittest.TestCase):
    def test_schedule_is_deterministic_and_dependency_ordered(self):
        calls = []
        def work(ctx):
            calls.append(ctx.item_id)
            return result()
        engine = WorkflowEngine([item('z', dependencies=('a',)), item('b'), item('a')], {'work': work})
        self.assertEqual(engine.plan, ('a', 'b', 'z'))
        self.assertEqual(engine.run()['status'], 'PASS')
        self.assertEqual(calls, ['a', 'b', 'z'])
        self.assertEqual(engine.run()['attempts'], 3)

    def test_review_binds_artifact_and_acceptance_and_blocks_descendants(self):
        engine = WorkflowEngine([item(requires_review=True), item('next', dependencies=('build',))], {'work': lambda ctx: result()})
        report = engine.run()
        self.assertEqual(report['status'], 'PARTIAL')
        self.assertEqual(report['items']['next']['state'], 'BLOCKED')
        digest = report['items']['build']['evidence_digest']
        engine.review('build', reviewer='reviewer', evidence_digest=digest, accepted=True, assurance='SELF_DECLARED')
        self.assertEqual(engine.run()['status'], 'PASS')
        engine.revise_result('build', result(b'changed'))
        self.assertNotEqual(engine.report()['status'], 'PASS')
        self.assertEqual(engine.report()['items']['next']['state'], 'PENDING')
        with self.assertRaises(WorkflowError):
            engine.review('build', reviewer='reviewer', evidence_digest=digest, accepted=True, assurance='SELF_DECLARED')

    def test_self_review_rejected_and_rejection_is_not_success(self):
        engine = WorkflowEngine([item(requires_review=True)], {'work': lambda ctx: result()})
        digest = engine.run()['items']['build']['evidence_digest']
        with self.assertRaises(WorkflowError):
            engine.review('build', reviewer='author', evidence_digest=digest, accepted=True, assurance='SELF_DECLARED')
        engine.review('build', reviewer='reviewer', evidence_digest=digest, accepted=False, assurance='SELF_DECLARED')
        self.assertEqual(engine.report()['status'], 'FAIL')

    def test_failed_or_missing_or_extra_acceptance_cannot_pass(self):
        for checks in ({}, {'tests': False}, {'tests': 'PASS'}, {'tests': True, 'extra': True}):
            with self.subTest(checks=checks):
                engine = WorkflowEngine([item()], {'work': lambda ctx: result(checks=checks)})
                self.assertEqual(engine.run()['status'], 'FAIL')

    def test_failure_blocks_dependants_without_hiding_diagnostics(self):
        def work(ctx):
            if ctx.item_id == 'build':
                raise RuntimeError('private message is not exported')
            self.fail('dependent must not run')
        engine = WorkflowEngine([item(), item('next', dependencies=('build',))], {'work': work})
        report = engine.run()
        self.assertEqual(report['status'], 'FAIL')
        self.assertEqual(report['items']['next']['state'], 'BLOCKED')
        self.assertEqual(report['items']['build']['error'], 'CALLBACK_FAILED')
        self.assertNotIn('private message', str(report))

    def test_invalid_graph_and_unknown_callback_rejected_before_execution(self):
        for items in ([item('a', dependencies=('b',)), item('b', dependencies=('a',))],
                      [item('a', dependencies=('absent',))], [item(), item()]):
            with self.assertRaises(WorkflowError):
                WorkflowEngine(items, {'work': lambda ctx: result()})
        with self.assertRaises(WorkflowError):
            item('a', dependencies=('a',))
        with self.assertRaises(WorkflowError):
            WorkflowEngine([item()], {})

    def test_cancellation_before_and_during_callback_is_cooperative(self):
        token = Cancellation()
        token.cancel()
        engine = WorkflowEngine([item()], {'work': lambda ctx: self.fail('must not dispatch')}, cancellation=token)
        self.assertEqual(engine.run()['status'], 'CANCELLED')
        token = Cancellation()
        def work(ctx):
            token.cancel()
            ctx.check_cancelled()
            return result()
        self.assertEqual(WorkflowEngine([item()], {'work': work}, cancellation=token).run()['status'], 'CANCELLED')

    def test_resources_and_output_size_are_bounded(self):
        def work(ctx):
            ctx.consume(3)
            return result()
        engine = WorkflowEngine([item(resource_units=2)], {'work': work})
        self.assertEqual(engine.run()['items']['build']['error'], 'RESOURCE_LIMIT')
        engine = WorkflowEngine([item()], {'work': lambda ctx: result(b'123')}, max_artifact_bytes=2)
        self.assertEqual(engine.run()['status'], 'FAIL')
        engine = WorkflowEngine([item('a'), item('b')], {'work': lambda ctx: result()}, max_dispatches=1)
        self.assertEqual(engine.run()['status'], 'PARTIAL')
        self.assertEqual(engine.run()['attempts'], 1)

    def test_retry_requires_idempotency_new_evidence_and_finite_attempts(self):
        calls = []
        def work(ctx):
            calls.append(ctx.attempt)
            if ctx.attempt == 1:
                raise RetryableFailure('first-evidence')
            return result()
        engine = WorkflowEngine([item(max_attempts=3, idempotent=True)], {'work': work})
        self.assertEqual(engine.run()['status'], 'PASS')
        self.assertEqual(calls, [1, 2])
        calls.clear()
        engine = WorkflowEngine([item(max_attempts=3)], {'work': work})
        self.assertEqual(engine.run()['status'], 'FAIL')
        self.assertEqual(calls, [1])
        engine = WorkflowEngine([item(max_attempts=3, idempotent=True)], {'work': lambda ctx: (_ for _ in ()).throw(RetryableFailure('same'))})
        self.assertEqual(engine.run()['attempts'], 2)
        self.assertEqual(engine.report()['items']['build']['error'], 'REPEATED_FAILURE')

    def test_acceptance_change_invalidates_review_even_for_same_artifact(self):
        engine = WorkflowEngine([item(requires_review=True)], {'work': lambda ctx: result()})
        digest = engine.run()['items']['build']['evidence_digest']
        engine.review('build', reviewer='reviewer', evidence_digest=digest, accepted=True, assurance='SELF_DECLARED')
        engine.revise_result('build', result(checks={'tests': False}))
        self.assertEqual(engine.report()['status'], 'FAIL')

    def test_snapshot_is_detached_and_has_no_replay_authority(self):
        engine = WorkflowEngine([item()], {'work': lambda ctx: result()})
        engine.run()
        snapshot = engine.checkpoint()
        self.assertFalse(snapshot['durable'])
        self.assertFalse(snapshot['replay_authority'])
        snapshot['report']['items']['build']['state'] = 'FAIL'
        self.assertEqual(engine.report()['status'], 'PASS')

    def test_descendants_are_reexecuted_after_artifact_change(self):
        calls = []
        def work(ctx):
            calls.append(ctx.item_id)
            return result()
        engine = WorkflowEngine([item(), item('next', dependencies=('build',))], {'work': work})
        engine.run()
        engine.revise_result('build', result(b'new'))
        self.assertEqual(engine.run()['status'], 'PASS')
        self.assertEqual(calls, ['build', 'next', 'next'])
        self.assertEqual(engine.report()['attempts'], 3)

    def test_callback_cannot_swallow_a_resource_rejection_to_claim_success(self):
        def work(ctx):
            try:
                ctx.consume(1000)
            except WorkflowError:
                pass
            return result()
        engine = WorkflowEngine([item(resource_units=2)], {'work': work})
        self.assertEqual(engine.run()['status'], 'FAIL')

    def test_callback_names_are_data_and_history_is_bounded(self):
        with self.assertRaises(WorkflowError):
            WorkflowEngine([WorkItem('x', 'owner', '__import__', acceptance=('test',))], {'work': lambda ctx: result()})
        engine = WorkflowEngine([item(requires_review=True)], {'work': lambda ctx: result()}, max_events=1)
        digest = engine.run()['items']['build']['evidence_digest']
        engine.review('build', reviewer='reviewer', evidence_digest=digest, accepted=True, assurance='SELF_DECLARED')
        with self.assertRaises(WorkflowError):
            engine.revise_result('build', result(b'changed'))
        self.assertEqual(engine.report()['status'], 'PASS')

    def test_validation_prevents_mutability_and_unbounded_declarations(self):
        for kwargs in ({'resource_units': True}, {'max_attempts': 4}, {'acceptance': ()}, {'owner': ''}):
            values = dict(item_id='a', owner='author', callback_key='work', acceptance=('tests',))
            values.update(kwargs)
            with self.assertRaises(WorkflowError):
                WorkItem(**values)
        checks = {'tests': True}
        output = WorkResult(b'body', checks)
        checks['tests'] = False
        self.assertTrue(output.checks['tests'])
        with self.assertRaises(TypeError):
            output.checks['tests'] = False

    def test_artifacts_feed_dependencies_without_mutable_shared_results(self):
        contexts = []
        def work(ctx):
            contexts.append(ctx)
            body = ctx.dependency_artifacts.get('build', b'root')
            return result(body + b'-' + ctx.item_id.encode())
        engine = WorkflowEngine([item(), item('next', dependencies=('build',))], {'work': work})
        self.assertEqual(engine.run()['status'], 'PASS')
        self.assertEqual(engine.artifact('next'), b'root-build-next')
        with self.assertRaises(WorkflowError):
            contexts[0].consume()
        with self.assertRaises(TypeError):
            contexts[1].dependency_artifacts['build'] = b'changed'

    def test_global_memory_and_dispatch_budgets_survive_revision(self):
        engine = WorkflowEngine([item('a'), item('b')], {'work': lambda ctx: result(b'12')}, max_total_artifact_bytes=3)
        self.assertEqual(engine.run()['status'], 'FAIL')
        engine = WorkflowEngine([item(), item('next', dependencies=('build',))], {'work': lambda ctx: result()}, max_dispatches=2)
        engine.run()
        engine.revise_result('build', result(b'new'))
        self.assertEqual(engine.run()['status'], 'PARTIAL')
        self.assertEqual(engine.report()['attempts'], 2)

    def test_process_control_exceptions_leave_terminal_state_and_no_retry(self):
        for error_type in (KeyboardInterrupt, SystemExit, GeneratorExit, BaseException):
            calls = []
            def work(ctx):
                calls.append(ctx)
                raise error_type('private interruption detail')
            engine = WorkflowEngine([item()], {'work': work})
            with self.subTest(error_type=error_type), self.assertRaises(error_type):
                engine.run()
            report = engine.report()
            self.assertEqual(report['items']['build']['state'],
                             'CANCELLED' if error_type is KeyboardInterrupt else 'FAILED')
            self.assertNotIn('private interruption detail', str(report))
            engine.run()
            self.assertEqual(len(calls), 1)
            with self.assertRaises(WorkflowError):
                calls[0].consume()


if __name__ == '__main__':
    unittest.main()
