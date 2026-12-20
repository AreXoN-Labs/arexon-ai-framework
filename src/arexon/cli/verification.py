"""C08 task verification for an explicitly provided trusted host."""

import re

from arexon.contracts import envelope
from arexon.contracts.validation import require


_SUMMARY = {
    "ELIGIBLE": ("OK", "Current evidence permits a separately authorized task transition."),
    "INCOMPLETE": ("INCOMPLETE", "Required task verification evidence is incomplete."),
    "FAIL": ("FAILED", "At least one required task check failed."),
}

_INCOMPLETE = {
    "TASK_NOT_OBSERVED": ("NOT_RUN", "Checks require an observed task revision."),
    "TASK_BLOCKED": ("BLOCKED", "The recorded task is blocked."),
    "SUBJECT_UNAVAILABLE": ("BLOCKED", "A required verification subject is unavailable."),
    "INSTRUCTIONS_UNOBSERVED": ("PARTIAL", "Current mandatory instruction evidence is unavailable."),
    "REVIEW_REQUIRED": ("PARTIAL", "A current independent review is required."),
}


class VerificationCLIHost:
    """Run a local gate using task state, evidence, and a ticket from the host."""

    def __init__(self, lookup, *, ledger=None):
        require(callable(lookup), "INVALID_INPUT trusted task lookup")
        self._lookup = lookup
        self._ledger = ledger

    def run(self, args):
        require(len(args) == 4 and args[0] == "verify" and args[2] == "--task"
                and args[1] in ("evaluate", "record", "complete")
                and re.fullmatch(r"tsk-[0-9a-f]{32}", args[3]), "INVALID_INPUT verification arguments")
        command, task_id = args[1], args[3]
        require(command == "evaluate" or self._ledger is not None, "UNSUPPORTED trusted task ledger")
        resources = self._lookup(task_id)
        require(resources is not None, "UNAVAILABLE task observation")
        task, gate, ticket = resources
        require(task["record_id"] == task_id, "DRIFT task identity")
        if command != "evaluate":
            require(task["project_id"] == self._ledger.project["project_id"], "DRIFT project identity")
            result = (self._ledger.record_review(task_id, gate, ticket) if command == "record"
                      else self._ledger.verify_task(task_id, gate, ticket))
            summary = "Durable metadata recorded for " + result["record_id"] + "."
            value = envelope("verify." + command)
            value.update(project_id=task["project_id"], scope="Trusted local task metadata write",
                         record_refs=[result["record_id"]])
            return value, summary
        observed = gate.evaluate(task, review=ticket)
        status = observed["status"]
        require(status in _SUMMARY, "INVALID_INPUT gate status")
        outcome, message = _SUMMARY[status]
        check_status = None
        if status == "INCOMPLETE":
            check_status, message = _INCOMPLETE.get(observed.get("reason"), ("BLOCKED", message))
            if check_status == "PARTIAL" and not observed.get("checks"):
                check_status = "BLOCKED"
        digest = observed.get("evidence_digest")
        if digest is not None:
            require(type(digest) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", digest),
                    "INVALID_INPUT verification evidence digest")
            message += f" Evidence digest {digest}."
        value = envelope(
            "verify.evaluate", outcome, message=None if outcome == "OK" else message,
            remedy="Recheck the current task, required evidence and independent review.",
        )
        value.update(project_id=task["project_id"],
                     scope="Trusted local task evidence evaluation")
        if check_status is not None:
            value["check_status"] = check_status
            value["diagnostics"][0]["status"] = check_status
            message = f"{check_status}. {message}"
        return value, message
