from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from arexon.cli import result_for
from arexon.cli.verification import VerificationCLIHost
from arexon.contracts.validation import ContractError, validate_record


class VerificationCLIHostTests(unittest.TestCase):
    task_id = "tsk-" + "a" * 32
    arguments = ["verify", "evaluate", "--task", task_id]

    def test_command_is_available_only_with_an_explicit_trusted_host(self):
        response, _ = result_for(self.arguments, None)
        self.assertEqual(response["outcome"], "UNSUPPORTED")
        task = {"record_id": self.task_id, "project_id": "prj-" + "b" * 32}
        gate = Mock()
        gate.evaluate.return_value = {"status": "ELIGIBLE", "checks": {"one": "PASS"},
                                      "task_revision": 2, "evidence_digest": "sha256:" + "c" * 64}
        ticket = object()
        lookup = Mock(return_value=(task, gate, ticket))
        value, summary = result_for(self.arguments, None, verification_host=VerificationCLIHost(lookup))
        self.assertEqual(value["outcome"], "OK")
        self.assertEqual(value["project_id"], task["project_id"])
        self.assertIn(gate.evaluate.return_value["evidence_digest"], summary)
        validate_record(value)
        lookup.assert_called_once_with(self.task_id)
        gate.evaluate.assert_called_once_with(task, review=ticket)

    def test_cli_rejects_mutation_and_unknown_task_before_any_read(self):
        lookup = Mock()
        host = VerificationCLIHost(lookup)
        for arguments in (self.arguments + ["--apply"], ["verify", "evaluate", "--task", "../private"]):
            with self.subTest(arguments=arguments):
                with self.assertRaises(ContractError):
                    result_for(arguments, None, verification_host=host)
        lookup.assert_not_called()

    def test_incomplete_or_failed_evidence_never_maps_to_success(self):
        task = {"record_id": self.task_id, "project_id": "prj-" + "b" * 32}
        gate = Mock()
        host = VerificationCLIHost(lambda _: (task, gate, None))
        for gate_status, outcome in (("INCOMPLETE", "INCOMPLETE"), ("FAIL", "FAILED")):
            with self.subTest(gate_status=gate_status):
                gate.evaluate.return_value = {"status": gate_status, "checks": {}}
                value, _ = result_for(self.arguments, None, verification_host=host)
                self.assertEqual(value["outcome"], outcome)
                validate_record(value)

    def test_incomplete_states_distinguish_execution_and_evidence_coverage(self):
        task = {"record_id": self.task_id, "project_id": "prj-" + "b" * 32}
        gate = Mock()
        host = VerificationCLIHost(lambda _: (task, gate, None))
        for reason, checks, expected in (
            ("TASK_NOT_OBSERVED", {}, "NOT_RUN"),
            ("TASK_BLOCKED", {}, "BLOCKED"),
            ("SUBJECT_UNAVAILABLE", {"one": "PASS"}, "BLOCKED"),
            ("INSTRUCTIONS_UNOBSERVED", {"one": "PASS"}, "PARTIAL"),
            ("REVIEW_REQUIRED", {"one": "PASS"}, "PARTIAL"),
            ("REVIEW_REQUIRED", {}, "BLOCKED"),
        ):
            with self.subTest(reason=reason, checks=checks):
                gate.evaluate.return_value = {"status": "INCOMPLETE", "reason": reason, "checks": checks}
                value, message = result_for(self.arguments, None, verification_host=host)
                self.assertEqual(value["outcome"], "INCOMPLETE")
                self.assertNotEqual(value["exit_code"], 0)
                self.assertEqual(value["check_status"], expected)
                self.assertEqual(value["diagnostics"][0]["status"], expected)
                self.assertTrue(message.startswith(expected + '. '))
                validate_record(value)

    def test_returned_task_must_match_requested_identity(self):
        task = {"record_id": "tsk-" + "0" * 32}
        gate = Mock()
        host = VerificationCLIHost(lambda _: (task, gate, None))
        with self.assertRaises(ContractError) as failure:
            result_for(self.arguments, None, verification_host=host)
        self.assertEqual(failure.exception.code, "DRIFT")
        gate.evaluate.assert_not_called()
