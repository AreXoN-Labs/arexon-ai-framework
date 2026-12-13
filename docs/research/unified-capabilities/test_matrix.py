#!/usr/bin/env python3
"""Negative research-register regression fixtures; no framework/upstream execution."""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest
from source_inputs import BASE, collect
from validate_matrix import load, validate

ROOT = Path(__file__).parent


class MatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_files, cls.source_records = collect(ROOT.resolve().parents[2])
        cls.baseline = load(ROOT)

    def reject(self, mutate, message):
        data = copy.deepcopy(self.baseline)
        mutate(data)
        with self.assertRaisesRegex(ValueError, re.escape(message)):
            validate(data, self.source_files, self.source_records)

    def test_00_positive_frozen_matrix(self):
        self.assertEqual(validate(self.baseline, self.source_files, self.source_records)["status"], "PASS")

    def test_01_missing_source_record(self):
        self.reject(lambda d: d["source-traceability.csv"].pop(), "Missing or foreign source record")

    def test_02_source_namespace_collision(self):
        def mutate(d):
            d["source-traceability.csv"][1]["record_id"] = d["source-traceability.csv"][0]["record_id"]
        self.reject(mutate, "Duplicate trace record ID")

    def test_03_wrong_upstream_pin(self):
        self.reject(lambda d: d["source-traceability.csv"][0].update(source_revisions="AreXoN@" + "0" * 40), "Wrong upstream pin")

    def test_04_wrong_logical_locator(self):
        self.reject(lambda d: d["source-traceability.csv"][0].update(source_locator="record/999999"), "Wrong source pin/locator/record identity")

    def test_05_unjustified_exclusion(self):
        def mutate(d):
            next(r for r in d["source-traceability.csv"] if r["disposition"] == "EXCLUDED")["rationale"] = ""
        self.reject(mutate, "Unjustified exclusion or mapping")

    def test_06_unexecuted_target_promotion(self):
        self.reject(lambda d: d["capability-catalog.json"][0].update(target_execution="PASS"), "Target qualification promoted")

    def test_07_unverified_is_not_absent(self):
        def mutate(d):
            next(r for r in d["competitive-capability-matrix.csv"] if not r["evidence_refs"])["source_observation"] = "ABSENT"
        self.reject(mutate, "Unverified behavior relabeled absent")

    def test_08_mcp_license_boundary_loss(self):
        def mutate(d):
            row = next(r for r in d["source-traceability.csv"] if "Root LICENSE declares an MIT-to-Apache" in r["inherited_qualification"])
            value = json.loads(row["inherited_qualification"])
            value.pop("licensing")
            row["inherited_qualification"] = json.dumps(value)
        self.reject(mutate, "Inherited qualification or license lost")

    def test_09_subject_is_not_implementation(self):
        def mutate(d):
            source = next(r for r in d["source-traceability.csv"] if r["input_path"].endswith("functional-matrix.csv") and r["original_id"] == "CAP-3323")
            cap = next(c for c in d["capability-catalog.json"] if c["capability_id"] == "UCF-007")
            cap["available_implementations"].append({"record_id": source["record_id"]})
        self.reject(mutate, "Unadmitted or lost implementation claim")

    def test_10_procedure_does_not_prove_stronger_gate(self):
        def mutate(d):
            row = next(r for r in d["competitive-capability-matrix.csv"] if r["project_id"] == "superpowers" and r["capability_id"] == "UCF-043")
            row["target_contract_coverage"] = "FULL"
        self.reject(mutate, "Source overlap promoted to full target contract")

    def test_11_context_keeper_use_case_not_lost(self):
        def mutate(d):
            row = next(r for r in d["specialist-use-cases.csv"] if r["source_path"] == "skills/ck/SKILL.md")
            row["capability_ids"] = "UCF-011;UCF-014;UCF-050"
        self.reject(mutate, "Context Keeper memory behavior lost")

    def test_12_carrier_prefix_is_not_task_domain(self):
        def mutate(d):
            row = next(r for r in d["specialist-use-cases.csv"] if r["source_path"] == "agents/network-architect.md")
            row["package_family"] = "ai"
        self.reject(mutate, "Carrier prefix distorted package domain")

    def test_13_cyclic_requirements(self):
        def mutate(d):
            cap = next(c for c in d["capability-catalog.json"] if c["capability_id"] == "UCF-069")
            cap["dependencies"].append("UCF-069")
        self.reject(mutate, "Dependency cycle")

    def test_14_duplicate_product_name(self):
        def mutate(d):
            d["capability-catalog.json"][1]["name"] = d["capability-catalog.json"][0]["name"]
        self.reject(mutate, "Duplicate capability name")

    def test_15_no_automatic_reuse_clearance(self):
        self.reject(lambda d: d["licensing-decision-register.csv"][0].update(code_reuse="PASS: freely copy"), "Unresolved reuse rights promoted")

    def test_16_changed_input_digest(self):
        self.reject(lambda d: d["input-manifest.json"]["source_files"][0].update(sha256="0" * 64), "Input blob/digest/identity mismatch")

    def test_17_coordinated_document_admission(self):
        def mutate(d):
            rid, cid = "INPUT-048::record/380", "UCF-078"
            edge = next(e for e in d["mapping-edges.csv"] if e["record_id"] == rid and e["capability_id"] == cid)
            edge["relation"] = "source_component_partial_overlap"
            source = next(r for r in d["source-traceability.csv"] if r["record_id"] == rid)
            admission = dict(d["implementation-source-admission.csv"][0])
            admission.update(record_id=rid, capability_id=cid, edge_id=edge["edge_id"],
                             admitted_relation=edge["relation"], input_record_sha256=source["record_sha256"])
            d["implementation-source-admission.csv"].append(admission)
        self.reject(mutate, "Document/type/test promoted to implementation")

    def test_18_benchmark_denominator(self):
        self.reject(lambda d: d["benchmark-protocol.json"]["main"].update(planned_attempts=719), "Benchmark denominator mismatch")

    def test_19_decision_register_drift(self):
        self.reject(lambda d: d["classification-decisions.csv"][0].update(decision="KEEP"), "Decision register mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(MatrixGuards)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    report = dict(observed_utc=datetime.now(timezone.utc).isoformat(), status="PASS" if result.wasSuccessful() else "FAIL",
                  scope="Original research validator: one positive and nineteen negative register/semantic-regression guards; no upstream/framework runtime tests",
                  accepted_revision=BASE, test_cases=result.testsRun, positive_cases=1, negative_cases=19,
                  failures=len(result.failures), errors=len(result.errors),
                  validator_sha256=hashlib.sha256((ROOT / "validate_matrix.py").read_bytes()).hexdigest(),
                  source_reader_sha256=hashlib.sha256((ROOT / "source_inputs.py").read_bytes()).hexdigest(),
                  semantic_completeness="PARTIAL", external_execution="NOT_RUN")
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
