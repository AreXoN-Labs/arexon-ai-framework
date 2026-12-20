"""Verify an archived task and freshly observed evidence in a trusted local host."""

import hashlib
import re

from arexon.contracts.validation import canonical, identity, require, strict_json
from arexon.policies.admission import scoped_intent
from arexon.workflows.task import validate_task_baseline


class TaskGate:
    """Recheck exact task inputs and use only tickets from the host admission service.

    The host supplies the archived baseline, attested author and callbacks
    bound to its current authorized reads, instruction evidence and review
    admission. The read callback returns the current (revision, bytes), or
    None when unavailable. Eligibility is data for a separately authorized
    state transition.
    """

    def __init__(self, baseline, criteria, subjects, *, contracts, read_subject,
                 observe_instructions, verify_review, author_id, actor_id,
                 config_digest, policy_digest):
        require(all(callable(callback) for callback in
                    (read_subject, observe_instructions, verify_review)),
                "INVALID_INPUT trusted observations")
        prepared = validate_task_baseline(baseline, criteria, subjects, contracts=contracts)
        self._contracts = contracts
        self._baseline = prepared["task"]
        require(type(author_id) is str and bool(author_id)
                and author_id == self._baseline["owner"]["actor_id"], "DENIED author binding")
        self._author_id = author_id
        self._baseline_digest = prepared["task_digest"]
        self._criteria_digest = prepared["acceptance_digest"]
        plan = contracts.sidecar(criteria, "AcceptancePlan")
        self._subjects = {}
        self._checks = {}
        for subject in subjects:
            subject_id = subject["record_id"]
            self._subjects[subject_id] = contracts.record(subject, subject["record_type"])
        for check in plan["checks"]:
            self._checks.setdefault(check["subject_id"], []).append(check)
        self._read_subject = read_subject
        self._observe_instructions = observe_instructions
        self._verify_review = verify_review
        self._scope = dict(project_id=self._baseline["project_id"], actor_id=actor_id,
                           task_id=self._baseline["record_id"], config_digest=config_digest,
                           policy_digest=policy_digest, action="review.attest",
                           resource_id=self._baseline["record_id"])

    def require_scope(self, *, project_id, actor_id, config_digest, policy_digest):
        expected = dict(project_id=project_id, actor_id=actor_id,
                        config_digest=config_digest, policy_digest=policy_digest)
        require(all(self._scope[key] == value for key, value in expected.items()),
                "DENIED review and task-write scope differ")

    def _observe(self, task):
        current = self._contracts.record(task, "Task")
        lifecycle = {"state", "revision", "created_at"}
        require(all(current[key] == value for key, value in self._baseline.items()
                    if key not in lifecycle), "DRIFT task baseline")
        require(current["revision"] >= self._baseline["revision"], "DRIFT older task revision")
        if current["state"] in {"PLANNED", "STARTED", "CLAIMED", "BLOCKED"}:
            reason = "TASK_BLOCKED" if current["state"] == "BLOCKED" else "TASK_NOT_OBSERVED"
            return {"status": "INCOMPLETE", "reason": reason, "checks": {}}
        require(current["state"] == "OBSERVED" and current["revision"] > self._baseline["revision"],
                "INCOMPLETE task observation")

        checks = {}
        missing_subject = False
        for subject_id, subject in self._subjects.items():
            try:
                observed = self._read_subject(strict_json(canonical(subject)))
            except OSError:
                observed = None
            if observed is None:
                missing_subject = True
                continue
            require(type(observed) is tuple and len(observed) == 2,
                    "INVALID_INPUT subject observation")
            revision, raw = observed
            require(type(revision) is int and revision == subject["revision"],
                    "DRIFT subject revision")
            require(type(raw) is bytes, "INVALID_INPUT subject bytes")
            observed_digest = "sha256:" + hashlib.sha256(raw).hexdigest()
            require(observed_digest == subject["digest"] and len(raw) == subject["byte_length"],
                    "DRIFT subject bytes")
            for check in self._checks.get(subject_id, ()):
                if check["kind"] == "UTF8_LITERAL_PRESENT":
                    try:
                        passed = check["literal"] in raw.decode("utf-8")
                    except UnicodeDecodeError:
                        passed = False
                else:
                    passed = observed_digest == check["expected_digest"]
                checks[check["check_id"]] = "PASS" if passed else "FAIL"

        if "FAIL" in checks.values():
            return {"status": "FAIL", "reason": "REQUIRED_CHECK_FAILED", "checks": checks}
        if missing_subject:
            return {"status": "INCOMPLETE", "reason": "SUBJECT_UNAVAILABLE", "checks": checks}
        coverage = self._observe_instructions(current)
        if coverage is None:
            return {"status": "INCOMPLETE", "reason": "INSTRUCTIONS_UNOBSERVED", "checks": checks}
        require(type(coverage) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", coverage),
                "INVALID_INPUT instruction evidence identity")
        evidence = identity({
            "task_baseline": self._baseline_digest,
            "task_revision": current["revision"],
            "criteria": self._criteria_digest,
            "subjects": {key: identity(value) for key, value in self._subjects.items()},
            "instructions": coverage,
            "checks": checks,
        })
        return {"status": "INCOMPLETE", "reason": "REVIEW_REQUIRED", "checks": checks,
                "evidence_digest": evidence, "task_revision": current["revision"]}

    def review_intent(self, task):
        observation = self._observe(task)
        require("evidence_digest" in observation, "INCOMPLETE current check and instruction evidence")
        return scoped_intent(**self._scope, payload_digest=observation["evidence_digest"])

    def evaluate(self, task, *, review=None):
        observation = self._observe(task)
        if review is None or "evidence_digest" not in observation:
            return observation
        intent = scoped_intent(**self._scope, payload_digest=observation["evidence_digest"])
        receipt = self._verify_review(review, intent)
        require(receipt["identity_assurance"] == "OPERATOR_ATTESTED", "DENIED reviewer assurance")
        reviewer = receipt["details"]["human_identity"]
        require(reviewer != self._author_id, "DENIED independent review")
        return dict(observation, status="ELIGIBLE", reason="CURRENT_INDEPENDENT_REVIEW",
                    review_ticket_id=receipt["ticket_id"], reviewer_id=reviewer)
