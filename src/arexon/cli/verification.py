"""C08 task verification for an explicitly provided trusted host."""

import re

from arexon.contracts import envelope
from arexon.contracts.validation import require


_SUMMARY = {
    "ELIGIBLE": ("OK", "Current evidence permits a separately authorized task transition."),
    "INCOMPLETE": ("INCOMPLETE", "Required task verification evidence is incomplete."),
    "FAIL": ("FAILED", "At least one required task check failed."),
}


class VerificationCLIHost:
    """Run a local gate using task state, evidence, and a ticket from the host."""

    def __init__(self, lookup):
        require(callable(lookup), "INVALID_INPUT trusted task lookup")
        self._lookup = lookup

    def run(self, args):
        require(len(args) == 4 and args[:3] == ["verify", "evaluate", "--task"]
                and re.fullmatch(r"tsk-[0-9a-f]{32}", args[3]), "INVALID_INPUT verification arguments")
        task_id = args[3]
        resources = self._lookup(task_id)
        require(resources is not None, "UNAVAILABLE task observation")
        task, gate, ticket = resources
        require(task["record_id"] == task_id, "DRIFT task identity")
        observed = gate.evaluate(task, review=ticket)
        status = observed["status"]
        require(status in _SUMMARY, "INVALID_INPUT gate status")
        outcome, message = _SUMMARY[status]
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
        return value, message
