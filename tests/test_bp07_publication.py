import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from arexon.contracts.validation import ContractError, identity
from arexon.policies.publication import preview_publication


def describe(view, subject, raw):
    return {"view": view, "subject_digest": identity(subject),
            "byte_digest": "sha256:" + hashlib.sha256(raw).hexdigest()}


class PublicationPreviewTests(unittest.TestCase):
    def setUp(self):
        self.content = b"Public guide"
        self.history = b"Old approved revision"
        self.parts = {
            "OUTGOING_CONTENT": self.content,
            "OUTGOING_HISTORY": self.history,
        }
        self.inventory = [describe(view, "opaque object", raw)
                          for view, raw in self.parts.items()]

    def preview(self, **overrides):
        arguments = {
            "inventory": self.inventory,
            "expected_inventory_digest": identity(self.inventory),
            "destination_digest": identity("public topic branch"),
            "complete_views": tuple(self.parts),
            "read_exact": lambda entry: self.parts[entry["view"]],
        }
        return preview_publication(**(arguments | overrides))

    def test_scans_content_and_history_before_manual_review(self):
        result = self.preview()
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertTrue(result["complete"])
        self.assertEqual(result["scanned"], 2)
        self.assertEqual(result["publication"], "NOT_PERFORMED")
        partial = self.preview(complete_views=("OUTGOING_CONTENT",))
        self.assertEqual(partial["status"], "INCOMPLETE")
        self.assertFalse(partial["complete"])

    def test_history_findings_block_and_omit_matched_values(self):
        value = b"Example only: /Users/private-preview-canary"
        self.parts["OUTGOING_HISTORY"] = value
        self.inventory[1] = describe("OUTGOING_HISTORY", "old revision", value)
        result = self.preview(canaries=(b"private-preview-canary",))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["entries"][1]["findings"], ["PATH", "CANARY"])
        self.assertNotIn("private-preview-canary", json.dumps(result))

    def test_missing_bytes_changed_bytes_and_interruption_remain_incomplete(self):
        self.parts["OUTGOING_HISTORY"] = b"Different revision"
        self.assertEqual(self.preview()["entries"][1]["status"], "DRIFT")
        self.parts["OUTGOING_HISTORY"] = None
        self.assertEqual(self.preview()["status"], "INCOMPLETE")
        checkpoints = iter((False, True))
        result = self.preview(is_cancelled=lambda: next(checkpoints))
        self.assertTrue(result["interrupted"])
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["scanned"], 1)

    def test_changed_inventory_pin_fails_before_reads(self):
        with self.assertRaises(ContractError) as error:
            self.preview(expected_inventory_digest=identity([]),
                         read_exact=lambda _: self.fail("unexpected read"))
        self.assertEqual(error.exception.code, "DRIFT")

    def test_cancellation_during_last_read_prevents_complete_preview(self):
        cancelled = False

        def read(entry):
            nonlocal cancelled
            cancelled = entry["view"] == "OUTGOING_HISTORY"
            return self.parts[entry["view"]]

        result = self.preview(read_exact=read, is_cancelled=lambda: cancelled)
        self.assertTrue(result["interrupted"])
        self.assertFalse(result["complete"])
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["scanned"], 2)
