"""Offline behavior of the usage ledger, budget pool, and price quotation."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
import sys
from threading import Barrier
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from arexon.contracts.validation import MAX_INT, ContractError, canonical
from arexon.performance.accounting import BudgetPool, PriceSchedule, UsageLedger, quote_usage


EVIDENCE = "sha256:" + "a" * 64


def counts(input_tokens=7, cached=2, output=3, reasoning=1, tools=0):
    return dict(input_tokens=input_tokens, cached_input_tokens=cached, output_tokens=output,
                reasoning_output_tokens=reasoning, tool_calls=tools)


def add(ledger, scope, **kwargs):
    ledger.add_scope(scope, provider=kwargs.pop("provider", "provider"), model="model",
                     attempt_id="attempt-" + scope, **kwargs)


def record(ledger, scope, *, observation=None, outcome="SUCCEEDED", source_digest=None):
    ledger.observe(scope, "event", epoch=0, sequence=0,
                   counters=counts() if observation is None else observation, source_digest=source_digest)
    ledger.finish(scope, outcome)


class UsageLedgerTests(unittest.TestCase):
    def test_equal_counts_and_event_ids_in_distinct_scopes_are_separate(self):
        ledger = UsageLedger("task")
        add(ledger, "root", expected_children=2, parent_includes_children=False)
        add(ledger, "one", parent_id="root", source_kind="OBSERVED")
        add(ledger, "two", parent_id="root", provider="other-provider")
        record(ledger, "root")
        record(ledger, "one", outcome="FAILED", source_digest=EVIDENCE)
        record(ledger, "two")
        report = ledger.report()
        self.assertEqual(report["status"], "COMPLETE")
        self.assertEqual(report["all_attempts"]["total_tokens"], 30)
        self.assertEqual(report["all_attempts"]["cached_input_tokens"], 6)
        self.assertEqual(report["all_attempts"]["reasoning_output_tokens"], 3)
        self.assertEqual(report["successful_attempts"]["total_tokens"], 20)
        self.assertIsNone(report["attribution"])
        failed = report["scopes"][1]
        self.assertEqual(failed["source_kind"], "OBSERVED")
        self.assertEqual(failed["epochs"][0]["source_digest"], EVIDENCE)
        self.assertEqual((failed["attempt_id"], failed["parent_id"], failed["outcome"]),
                         ("attempt-one", "root", "FAILED"))
        self.assertEqual(failed["counters"]["total_tokens"], 10)
        self.assertEqual(report["source_authenticity"], "UNVERIFIED")
        canonical(report)
        failed["epochs"][0]["counters"]["input_tokens"] = 999
        self.assertEqual(ledger.report()["scopes"][1]["epochs"][0]["counters"]["input_tokens"], 7)

    def test_replay_and_reset_keep_prior_epoch_usage(self):
        ledger = UsageLedger("task", sample_limit=3)
        add(ledger, "root")
        original = dict(epoch=0, sequence=1, counters=counts())
        self.assertTrue(ledger.observe("root", "sample", **original))
        self.assertFalse(ledger.observe("root", "sample", **original))
        ledger.observe("root", "later", epoch=0, sequence=3, counters=counts(10, 4))
        with self.assertRaises(ContractError):
            ledger.observe("root", "sample", **dict(original, counters=counts(8)))
        with self.assertRaises(ContractError):
            ledger.observe("root", "later-arrival", epoch=0, sequence=2, counters=counts(11, 4))
        with self.assertRaises(ContractError):
            ledger.observe("root", "sample", epoch=1, sequence=0, counters=counts(4))
        ledger.observe("root", "sample", epoch=1, sequence=0, counters=counts(4), reset=True)
        with self.assertRaises(ContractError):
            ledger.observe("root", "overflow", epoch=1, sequence=1, counters=counts(5))
        ledger.finish("root", "FAILED")
        self.assertFalse(ledger.observe("root", "sample", **original))
        report = ledger.report()
        self.assertEqual(report["sample_count"], 3)
        self.assertEqual(report["all_attempts"]["total_tokens"], 20)
        self.assertEqual(report["successful_attempts"]["total_tokens"], 0)
        self.assertEqual([row["counters"]["input_tokens"] for row in report["scopes"][0]["epochs"]],
                         [10, 4])

    def test_sparse_observations_cannot_erase_known_counter_or_partition_floors(self):
        ledger = UsageLedger("task")
        add(ledger, "root", source_kind="OBSERVED")
        with self.assertRaises(ContractError):
            ledger.observe("root", "a", epoch=0, sequence=0, counters=counts())
        ledger.observe("root", "a", epoch=0, sequence=0, counters=counts(), source_digest=EVIDENCE)
        for malformed in (counts(True), counts(7, 8), counts(8, 4), counts(7, -1), {"extra": 0}):
            with self.subTest(malformed=malformed), self.assertRaises(ContractError):
                ledger.observe("root", "b", epoch=0, sequence=1, counters=malformed, source_digest=EVIDENCE)
        ledger.observe("root", "sparse", epoch=0, sequence=2, counters={"input_tokens": 9},
                       source_digest=EVIDENCE)
        with self.assertRaises(ContractError):
            ledger.observe("root", "sparse", epoch=0, sequence=2,
                           counters={"input_tokens": 9, "tool_calls": None}, source_digest=EVIDENCE)
        with self.assertRaises(ContractError):
            ledger.observe("root", "decreased", epoch=0, sequence=3, counters=counts(8), source_digest=EVIDENCE)
        ledger.finish("root", "SUCCEEDED")
        self.assertIsNone(ledger.report()["all_attempts"])
        self.assertEqual(ledger.report()["scopes"][0]["counters"]["input_tokens"], 9)
        self.assertIsNone(ledger.report()["scopes"][0]["counters"]["cached_input_tokens"])

    def test_missing_and_unfinished_children_remain_partial(self):
        ledger = UsageLedger("task")
        add(ledger, "root", expected_children=1, parent_includes_children=False)
        record(ledger, "root")
        self.assertIn("MISSING_CHILD_SCOPE", ledger.report()["coverage_reasons"]["root"])
        self.assertIsNone(ledger.report()["all_attempts"])
        add(ledger, "child", parent_id="root")
        self.assertIn("UNFINISHED_SCOPE", ledger.report()["coverage_reasons"]["child"])
        self.assertIsNone(ledger.report()["all_attempts"])
        record(ledger, "child")
        self.assertEqual(ledger.report()["all_attempts"]["total_tokens"], 20)

    def test_known_inclusive_parent_counts_child_once_and_mixed_success_remains_unknown(self):
        ledger = UsageLedger("task")
        add(ledger, "root", expected_children=1, parent_includes_children=True)
        add(ledger, "failed", parent_id="root")
        record(ledger, "root", observation=counts(12, 4, 7, 2))
        record(ledger, "failed", outcome="FAILED")
        report = ledger.report()
        self.assertEqual(report["all_attempts"]["total_tokens"], 19)
        self.assertEqual(report["attribution"], {"provider": "provider", "model": "model"})
        self.assertEqual(report["successful_attempts_reason"], "INCLUSIVE_MIXED_OUTCOMES")
        self.assertIsNone(report["successful_attempts"])

    def test_unknown_overlap_and_impossible_inclusive_partitions_remain_partial(self):
        for mode, reason in ((None, "UNKNOWN_CHILD_OVERLAP"), (True, "INCONSISTENT_CHILD_COVERAGE")):
            with self.subTest(mode=mode):
                ledger = UsageLedger("task")
                add(ledger, "root", expected_children=1, parent_includes_children=mode)
                add(ledger, "child", parent_id="root")
                record(ledger, "root", observation=counts(10, 6))
                record(ledger, "child", observation=counts(9, 3))
                report = ledger.report()
                self.assertIsNone(report["all_attempts"])
                self.assertIn(reason, report["coverage_reasons"]["root"])

    def test_incomplete_child_tool_counts_cannot_hide_a_contradictory_parent_count(self):
        ledger = UsageLedger("task")
        add(ledger, "root", expected_children=2, parent_includes_children=True)
        add(ledger, "one", parent_id="root")
        add(ledger, "two", parent_id="root")
        record(ledger, "root", observation=counts(20, 6, 8, 3, tools=1))
        record(ledger, "one", observation=counts(tools=2))
        record(ledger, "two", observation=counts(tools=None))
        report = ledger.report()
        self.assertIn("INCONSISTENT_CHILD_COVERAGE", report["coverage_reasons"]["root"])
        self.assertIsNone(report["all_attempts"])

    def test_bounds_and_empty_usage(self):
        ledger = UsageLedger("task", scope_limit=2)
        self.assertIsNone(ledger.report()["all_attempts"])
        with self.assertRaises(ContractError):
            add(ledger, "missing-parent", parent_id="absent")
        with self.assertRaises(ContractError):
            add(ledger, "a" * 129)
        add(ledger, "root", expected_children=1, parent_includes_children=False)
        with self.assertRaises(ContractError):
            add(ledger, "second-root")
        add(ledger, "child", parent_id="root")
        with self.assertRaises(ContractError):
            add(ledger, "extra", parent_id="root")
        record(ledger, "root", observation=counts(MAX_INT, 0, 0, 0))
        record(ledger, "child")
        self.assertIsNone(ledger.report()["all_attempts"])
        self.assertEqual(ledger.report()["scopes"][0]["counters"]["input_tokens"], MAX_INT)


class BudgetPoolTests(unittest.TestCase):
    def test_nested_partition_and_failed_usage_charge_only_once(self):
        pool = BudgetPool({"requests": 10, "context_tokens": 100, "input_tokens": 80})
        pool.reserve("parent", owner="owner", limits={"requests": 8, "context_tokens": 80})
        pool.reserve("child", owner="owner", parent_id="parent",
                     limits={"requests": 5, "context_tokens": 50})
        pool.reserve("grandchild", owner="owner", parent_id="child",
                     limits={"requests": 3, "context_tokens": 30})
        self.assertEqual(pool.report()["dimensions"]["requests"]["available_optional"], 2)
        with self.assertRaises(ContractError):
            pool.reserve("large", owner="owner", parent_id="parent", limits={"requests": 4})
        with self.assertRaises(ContractError):
            pool.reconcile("parent", owner="owner", outcome="SUCCEEDED", used={"requests": 1})
        pool.reconcile("grandchild", owner="owner", outcome="FAILED",
                       used={"requests": 2, "context_tokens": 19})
        pool.reconcile("child", owner="owner", outcome="SUCCEEDED",
                       used={"requests": 1, "context_tokens": 8})
        pool.reconcile("parent", owner="owner", outcome="SUCCEEDED",
                       used={"requests": 1, "context_tokens": 12})
        report = pool.report()
        self.assertEqual(report["dimensions"]["requests"]["available_optional"], 6)
        self.assertEqual(report["dimensions"]["context_tokens"]["optional_committed"], 39)
        self.assertEqual(report["reservations"][2]["outcome"], "FAILED")
        report["reservations"][0]["exclusive_usage"]["requests"] = 999
        self.assertEqual(pool.report()["reservations"][0]["exclusive_usage"]["requests"], 1)
        canonical(report)

    def test_required_envelope_and_logical_ownership(self):
        pool = BudgetPool({"requests": 10}, required_capacity={"requests": 4})
        with self.assertRaises(ContractError):
            pool.reserve("optional-large", owner="a", limits={"requests": 7})
        pool.reserve("optional", owner="a", limits={"requests": 6})
        pool.reserve("required", owner="a", limits={"requests": 4}, required=True)
        with self.assertRaises(ContractError):
            pool.reserve("optional-child", owner="a", parent_id="required", limits={"requests": 1})
        with self.assertRaises(ContractError):
            pool.reserve("foreign-child", owner="b", parent_id="required",
                         limits={"requests": 1}, required=True)
        with self.assertRaises(ContractError):
            pool.cancel("optional", owner="b", used={"requests": 0})
        pool.reserve("review", owner="a", parent_id="required", limits={"requests": 4}, required=True)
        pool.reconcile("review", owner="a", outcome="SUCCEEDED", used={"requests": 1})
        pool.reconcile("required", owner="a", outcome="SUCCEEDED", used={"requests": 0})
        row = pool.report()["dimensions"]["requests"]
        self.assertEqual(row["available_optional"], 0)
        self.assertEqual(row["available_required"], 3)

    def test_unknown_cancelled_usage_stays_held_until_late_evidence(self):
        pool = BudgetPool({"requests": 3, "input_tokens": 100})
        pool.reserve("parent", owner="a", limits={"requests": 3, "input_tokens": 100})
        pool.reserve("child", owner="a", parent_id="parent", limits={"requests": 3, "input_tokens": 100})
        pool.cancel("child", owner="a", used={"requests": 1})
        pool.cancel("parent", owner="a", used={"requests": 0, "input_tokens": 0})
        report = pool.report()
        self.assertEqual(report["dimensions"]["requests"]["available_optional"], 2)
        self.assertEqual(report["dimensions"]["input_tokens"]["available_optional"], 0)
        self.assertEqual(report["reservations"][1]["unknown_reserved_usage"], ["input_tokens"])
        with self.assertRaises(ContractError):
            pool.reserve("again", owner="a", limits={"input_tokens": 1})
        pool.cancel("child", owner="a", used={"input_tokens": 10})
        self.assertEqual(pool.report()["dimensions"]["input_tokens"]["available_optional"], 90)
        with self.assertRaises(ContractError):
            pool.cancel("child", owner="a", used={"requests": 0})
        with self.assertRaises(ContractError):
            pool.reserve("child", owner="a", limits={"requests": 1})

    def test_unknown_dimension_and_reported_overrun(self):
        pool = BudgetPool({"requests": 2}, reservation_limit=2)
        for limits in ({"input_tokens": 1}, {"requests": True}, {"cost": 1}, {"requests": None}):
            with self.subTest(limits=limits), self.assertRaises(ContractError):
                pool.reserve("invalid", owner="a", limits=limits)
        pool.reserve("one", owner="a", limits={"requests": 1})
        pool.reconcile("one", owner="a", outcome="FAILED", used={"requests": 3})
        report = pool.report()
        self.assertEqual(report["dimensions"]["requests"]["overrun"], 1)
        self.assertEqual(report["reservations"][0]["exclusive_usage"]["requests"], 3)
        self.assertIsNone(report["dimensions"]["input_tokens"]["available_optional"])
        self.assertEqual(report["provider_enforcement"], "UNAVAILABLE")
        self.assertEqual(report["monetary_enforcement"], "UNAVAILABLE")
        with self.assertRaises(ContractError):
            pool.reserve("next", owner="a", limits={"requests": 1})

    def test_concurrent_reservations_cannot_both_claim_one_request(self):
        pool = BudgetPool({"requests": 1})
        start = Barrier(2, timeout=5)

        def reserve(reservation_id):
            start.wait()
            try:
                pool.reserve(reservation_id, owner="owner", limits={"requests": 1})
            except ContractError as error:
                return error.code
            return "ADMITTED"

        with ThreadPoolExecutor(max_workers=2) as threads:
            results = list(threads.map(reserve, ("one", "two")))
        self.assertCountEqual(results, ["ADMITTED", "INCOMPLETE"])
        self.assertEqual(len(pool.report()["reservations"]), 1)


class PricingTests(unittest.TestCase):
    def setUp(self):
        self.rate = PriceSchedule(
            provider="provider", model="model", currency="USD", version="v1", source_digest=EVIDENCE,
            effective_at_epoch_us=10, expires_at_epoch_us=20, tokens_per_unit=10,
            uncached_input_micros=2, cached_input_micros=1, output_micros=3,
            tool_micros=2, tool_calls_per_unit=3,
        )
        self.request = dict(task_id="task", provider="provider", model="model",
                            observed_at_epoch_us=10, counters=counts(2, 1, 1, 1, 1),
                            coverage_complete=True)

    def test_components_and_different_units_round_up_only_once(self):
        ledger = UsageLedger("task")
        add(ledger, "root")
        record(ledger, "root", observation=self.request["counters"])
        report = ledger.report()
        result = quote_usage(self.rate, **dict(self.request, counters=report["all_attempts"]))
        # 2/10 + 1/10 + 3/10 + 2/3 is just over 1 micro-dollar.
        self.assertEqual(result["amount_micros"], 2)
        self.assertEqual(result["kind"], "ESTIMATED_CHARGE")
        self.assertEqual(result["pricing"]["source_digest"], EVIDENCE)
        self.assertEqual(result["observed_at_epoch_us"], 10)
        self.assertIsNone(result["invoice_reconciliation"])
        self.assertEqual(quote_usage(replace(self.rate, tool_micros=None),
                                     **dict(self.request, counters=counts(2, 1, 1, 1)))["amount_micros"], 1)
        canonical(result)

    def test_missing_or_drifted_pricing_inputs_remain_unknown(self):
        rate = replace(self.rate, cached_input_micros=None, tool_micros=None)
        result = quote_usage(rate, **dict(self.request, observed_at_epoch_us=20,
                                         coverage_complete=False, model="other"))
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertIsNone(result["amount_micros"])
        self.assertCountEqual(result["reasons"], [
            "MISSING_RATE:cached_input_micros", "MISSING_RATE:tool_micros",
            "OUTSIDE_PRICING_WINDOW", "PROVIDER_MODEL_MISMATCH", "INCOMPLETE_USAGE_COVERAGE",
        ])
        for value in (counts(tools=None), None):
            result = quote_usage(self.rate, **dict(self.request, counters=value))
            self.assertIsNone(result["amount_micros"])
            self.assertIn("MISSING_COUNT:tool_calls", result["reasons"])

    def test_malformed_prices_and_counters_are_rejected_and_large_arithmetic_is_exact(self):
        for edit in ({"output_micros": 0.1}, {"tokens_per_unit": True}, {"source_digest": "bad"}):
            with self.subTest(edit=edit), self.assertRaises(ContractError):
                replace(self.rate, **edit)
        with self.assertRaises(ContractError):
            quote_usage(self.rate, **dict(self.request, counters=dict(counts(), total_tokens=11)))
        rate = replace(self.rate, tokens_per_unit=MAX_INT, uncached_input_micros=MAX_INT - 1)
        result = quote_usage(rate, **dict(self.request, counters=counts(MAX_INT, 0, 0, 0)))
        self.assertEqual(result["amount_micros"], MAX_INT - 1)
        result = quote_usage(replace(rate, tokens_per_unit=1),
                             **dict(self.request, counters=counts(MAX_INT, 0, 0, 0)))
        self.assertEqual(result["reasons"], ["AMOUNT_OUT_OF_RANGE"])
        self.assertIsNone(result["amount_micros"])


if __name__ == "__main__":
    unittest.main()
