import hashlib
import unittest
from unittest.mock import Mock

from test_bp05_task_metadata import DOCUMENTS, task_fixture

from arexon.contracts.supplied import SuppliedContracts
from arexon.contracts.validation import ContractError, canonical, identity
from arexon.policies.admission import TrustedAdmissionHost, intent_key
from arexon.verification import TaskGate


class TaskGateTests(unittest.TestCase):
    def setUp(self):
        baseline, criteria, subjects = task_fixture()
        source, sidecar = subjects
        self.source_bytes = b"Original document with an acceptance marker."
        source.update(digest="sha256:" + hashlib.sha256(self.source_bytes).hexdigest(),
                      byte_length=len(self.source_bytes))
        criteria["source_set_digest"] = identity([
            {key: source[key] for key in ("record_id", "revision", "digest")}
        ])
        criteria["checks"][0]["expected_digest"] = source["digest"]
        self.current = dict(baseline, state="OBSERVED", revision=2)
        self.bodies = {source["record_id"]: (source["revision"], self.source_bytes)}
        self.coverage = identity(["confirmed instruction delivery"])
        self.issuer = object()
        self.gate = self.make_gate(baseline, criteria, subjects, sidecar)

    def make_gate(self, baseline, criteria, subjects, sidecar):
        body = canonical(criteria)
        sidecar.update(digest=identity(criteria), byte_length=len(body))
        self.bodies[sidecar["record_id"]] = (sidecar["revision"], body)
        return TaskGate(
            baseline, criteria, subjects, contracts=SuppliedContracts(DOCUMENTS),
            read_subject=lambda record: self.bodies.get(record["record_id"]),
            observe_instructions=lambda task: self.coverage,
            verify_review=lambda ticket, intent: self.admitted_host.check_approval(ticket, intent),
            author_id=baseline["owner"]["actor_id"],
            actor_id="local-operator", config_digest=identity("config"),
            policy_digest=identity("policy"),
        )

    def admission(self, intent):
        return TrustedAdmissionHost(
            project_id=intent["project_id"], actor_id=intent["actor_id"],
            config_digest=intent["config_digest"], policy_digest=intent["policy_digest"],
            issuer=self.issuer, host_ceiling=[intent_key(intent)],
        )

    def test_requires_an_admitted_independent_review_for_exact_evidence(self):
        intent = self.gate.review_intent(self.current)
        host = self.admission(intent)
        self.admitted_host = host
        self.assertEqual(self.gate.evaluate(self.current)["status"], "INCOMPLETE")
        for reviewer, assurance in (
            (self.current["owner"]["actor_id"], "OPERATOR_ATTESTED"),
            ("reviewer", "DECLARED"),
        ):
            with self.subTest(reviewer=reviewer, assurance=assurance):
                ticket = host.approve(intent, issuer=self.issuer,
                                      human_identity=reviewer, assurance=assurance)
                with self.assertRaises(ContractError):
                    self.gate.evaluate(self.current, review=ticket)
        ticket = host.approve(intent, issuer=self.issuer,
                              human_identity="reviewer", assurance="OPERATOR_ATTESTED")
        receipt = host.check_approval(ticket, intent)
        with self.assertRaises(ContractError):
            self.gate.evaluate(self.current, review=receipt)
        self.assertEqual(self.gate.evaluate(self.current, review=ticket)["status"],
                         "ELIGIBLE")

    def test_source_or_task_drift_rejects_previous_review(self):
        intent = self.gate.review_intent(self.current)
        host = self.admission(intent)
        self.admitted_host = host
        ticket = host.approve(intent, issuer=self.issuer,
                              human_identity="reviewer", assurance="OPERATOR_ATTESTED")
        with self.assertRaises(ContractError) as changed:
            self.gate.evaluate(dict(self.current, title="Changed task"), review=ticket)
        self.assertEqual(changed.exception.code, "DRIFT")
        self.bodies[self.current["source_ids"][0]] = (1, b"Changed document")
        with self.assertRaises(ContractError) as changed:
            self.gate.evaluate(self.current, review=ticket)
        self.assertEqual(changed.exception.code, "DRIFT")

    def test_missing_bytes_and_instruction_observation_remain_incomplete(self):
        self.coverage = None
        result = self.gate.evaluate(self.current)
        self.assertEqual((result["status"], result["reason"]), ("INCOMPLETE", "INSTRUCTIONS_UNOBSERVED"))
        self.assertEqual(result["checks"], {"acceptance-1": "PASS"})
        self.coverage = identity("new coverage")
        self.bodies.pop(self.current["acceptance_artifact_id"])
        result = self.gate.evaluate(self.current)
        self.assertEqual((result["status"], result["reason"]), ("INCOMPLETE", "SUBJECT_UNAVAILABLE"))

    def test_unobserved_tasks_do_not_read_subjects_or_mint_review_intent(self):
        self.gate._read_subject = Mock(side_effect=AssertionError("Unexpected source read"))
        for state, reason in (("PLANNED", "TASK_NOT_OBSERVED"), ("BLOCKED", "TASK_BLOCKED")):
            with self.subTest(state=state):
                task = dict(self.current, state=state)
                self.assertEqual(self.gate.evaluate(task), {
                    "status": "INCOMPLETE", "reason": reason, "checks": {},
                })
                with self.assertRaises(ContractError):
                    self.gate.review_intent(task)
        self.gate._read_subject.assert_not_called()

    def test_review_is_invalidated_by_changed_instruction_evidence(self):
        intent = self.gate.review_intent(self.current)
        host = self.admission(intent)
        self.admitted_host = host
        ticket = host.approve(intent, issuer=self.issuer,
                              human_identity="reviewer", assurance="OPERATOR_ATTESTED")
        self.coverage = identity("new coverage")
        with self.assertRaises(ContractError) as changed:
            self.gate.evaluate(self.current, review=ticket)
        self.assertEqual(changed.exception.code, "DRIFT")

    def test_foreign_host_ticket_and_unreviewed_lifecycle_revision_are_rejected(self):
        intent = self.gate.review_intent(self.current)
        self.admitted_host = self.admission(intent)
        foreign = self.admission(intent)
        ticket = foreign.approve(intent, issuer=self.issuer,
                                 human_identity="reviewer", assurance="OPERATOR_ATTESTED")
        with self.assertRaises(ContractError) as rejected:
            self.gate.evaluate(self.current, review=ticket)
        self.assertEqual(rejected.exception.code, "DENIED")
        ticket = self.admitted_host.approve(intent, issuer=self.issuer,
                                            human_identity="reviewer",
                                            assurance="OPERATOR_ATTESTED")
        with self.assertRaises(ContractError) as changed:
            self.gate.evaluate(dict(self.current, revision=3), review=ticket)
        self.assertEqual(changed.exception.code, "DRIFT")

    def test_same_bytes_at_a_newer_subject_revision_are_stale(self):
        source_id = self.current["source_ids"][0]
        self.bodies[source_id] = (2, self.source_bytes)
        with self.assertRaises(ContractError) as changed:
            self.gate.evaluate(self.current)
        self.assertEqual(changed.exception.code, "DRIFT")

    def test_literal_and_artifact_checks_report_the_actual_failed_condition(self):
        baseline, criteria, subjects = task_fixture()
        source, sidecar = subjects
        raw = self.source_bytes
        source.update(digest="sha256:" + hashlib.sha256(raw).hexdigest(),
                      byte_length=len(raw))
        criteria["source_set_digest"] = identity([
            {key: source[key] for key in ("record_id", "revision", "digest")}
        ])
        output = dict(sidecar, record_id="art-" + "f" * 32,
                      digest="sha256:" + hashlib.sha256(b"draft").hexdigest(), byte_length=5)
        subjects.append(output)
        self.bodies[output["record_id"]] = (output["revision"], b"draft")
        criteria["checks"][0].update(kind="UTF8_LITERAL_PRESENT",
                                     expected_digest=None, literal="acceptance marker")
        criteria["checks"].append({
            "check_id": "output", "kind": "ARTIFACT_SHA256_EQUALS",
            "subject_id": output["record_id"], "subject_revision": output["revision"],
            "expected_digest": identity("approved output"), "literal": None, "required": True,
        })
        baseline["acceptance_ids"].append("output")
        gate = self.make_gate(baseline, criteria, subjects, sidecar)
        result = gate.evaluate(dict(baseline, state="OBSERVED", revision=2))
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["checks"], {"acceptance-1": "PASS", "output": "FAIL"})

        criteria['checks'][0]['literal'] = 'required marker absent from the source'
        for order in (subjects, [sidecar, source, output]):
            with self.subTest(first_subject=order[0]['record_type']):
                gate = self.make_gate(baseline, criteria, order, sidecar)
                self.bodies.pop(sidecar['record_id'])
                result = gate.evaluate(dict(baseline, state='OBSERVED', revision=2))
                self.assertEqual(result['status'], 'FAIL')
                self.assertEqual(result['checks'], {'acceptance-1': 'FAIL', 'output': 'FAIL'})
                self.assertNotIn('evidence_digest', result)
