#!/usr/bin/env python3
"""Validate research integrity/relations against frozen Git inputs, not runtime parity."""
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
from collections import Counter
from source_inputs import BASE, collect, inherited_qualifiers

FILES = ("source-traceability.csv", "mapping-edges.csv", "ecc-functional-parity.csv",
         "competitive-capability-matrix.csv", "implementation-source-admission.csv",
         "implementation-priorities.csv", "dependency-analysis.csv", "specialist-use-cases.csv",
         "skill-agent-package-proposal.csv", "licensing-decision-register.csv", "alias-register.csv",
         "duplicate-content-register.csv", "compatibility-matrix.csv", "arexon-innovation-candidates.csv",
         "classification-decisions.csv")
DECISIONS = {"KEEP", "IMPROVE", "REPLACE", "REMOVE", "ADD", "INTEGRATE", "DEFER", "RESEARCH"}
PHASES = ["Foundation", "MVP", "Alpha", "Beta", "Release Candidate", "Stable 1.0", "Future Extensions"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(root):
    data = {}
    csv.field_size_limit(16 * 1024 * 1024)
    for name in FILES:
        with (root / name).open(newline="") as handle:
            data[name] = list(csv.DictReader(handle))
    for name in ("capability-catalog.json", "input-manifest.json", "summary.json", "data-contract.json",
                 "normalization-ontology.json", "benchmark-protocol.json"):
        data[name] = json.loads((root / name).read_text())
    return data


def validate(data, source_files, source_records):
    trace = data["source-traceability.csv"]
    catalog = data["capability-catalog.json"]
    edges = data["mapping-edges.csv"]
    summary = data["summary.json"]
    by_source = {r["record_id"]: r for r in source_records}
    by_trace = {r["record_id"]: r for r in trace}
    by_cap = {c["capability_id"]: c for c in catalog}
    by_edge = {e["edge_id"]: e for e in edges}
    require(len(by_trace) == len(trace), "Duplicate trace record ID")
    require(set(by_trace) == set(by_source), "Missing or foreign source record")
    require(len(by_cap) == len(catalog), "Duplicate capability ID")
    require(len({c["name"].strip().casefold() for c in catalog}) == len(catalog), "Duplicate capability name")
    require(len(by_edge) == len(edges), "Duplicate edge ID")
    manifest = data["input-manifest.json"]
    require(manifest["accepted_base"] == BASE, "Unapproved input revision")
    frozen = manifest["source_files"]
    require(len(frozen) == len(source_files), "Input file count mismatch")
    for actual, expected in zip(frozen, source_files):
        require(all(actual.get(key) == value for key, value in expected.items()), "Input blob/digest/identity mismatch")
    source_pins = [r["value"] for r in source_records if r["path"].endswith("ecosystem-2026-12/source-provenance.json")]
    pins = {p["id"]: p for p in source_pins}
    allowed_pins = {p["repository"] + "@" + p["head_sha"] for p in source_pins} | {"ECC@v2.2.3:c05b2d6614f62f6db0047669aa4eefb223d478f9", "AreXoN@" + BASE}
    for row in trace:
        raw = by_source[row["record_id"]]
        for target_key, source_key in (("input_id", "input_id"), ("input_path", "path"),
                                       ("source_locator", "locator"), ("original_id", "original_id"),
                                       ("record_sha256", "record_sha256"), ("source_kind", "kind")):
            require(row[target_key] == raw[source_key], "Wrong source pin/locator/record identity")
        require(json.loads(row["inherited_qualification"]) == inherited_qualifiers(raw), "Inherited qualification or license lost")
        require(row["disposition"] in ("MAPPED", "EXCLUDED"), "Unknown disposition")
        require(row["normalized_entity_type"] in data["normalization-ontology.json"], "Unknown source entity type")
        require(bool(row["rationale"].strip()), "Unjustified exclusion or mapping")
        require(row["target_qualification"] == "PARTIAL" and row["target_execution"] == "NOT_RUN", "Target qualification promoted")
        targets = [x for x in row["target_ids"].split(";") if x]
        require(row["disposition"] != "MAPPED" or targets, "Mapped source has no target")
        require(all(t in by_cap for t in targets), "Unknown target capability")
        require(row["input_url"] == "https://github.com/AreXoN-Labs/arexon-ai-framework/blob/" + BASE + "/" + raw["path"], "Input locator URL mismatch")
        require(set(filter(None, row["source_revisions"].split(";"))) <= allowed_pins, "Wrong upstream pin")
        value = raw["value"]
        if isinstance(value, dict):
            if value.get("source_id") in pins:
                p = pins[value["source_id"]]
                require(p["repository"] + "@" + p["head_sha"] in row["source_revisions"].split(";"), "Required upstream pin missing")
            legal_links = {value[k] for k in ("evidence", "source_url", "source", "locator", "license_evidence")
                           if isinstance(value.get(k), str) and value[k].startswith("https://")}
            require(set(filter(None, row["origin_locators"].split(";"))) <= legal_links, "Foreign source locator")
        for target in targets:
            require(row["record_id"] + "=>" + target in by_edge, "Source-target edge missing")
    relations = set(data["data-contract.json"]["mapping_edge_relations"])
    for edge in edges:
        require(edge["record_id"] in by_trace and edge["capability_id"] in by_cap, "Dangling mapping edge")
        require(edge["capability_id"] in by_trace[edge["record_id"]]["target_ids"].split(";"), "Foreign edge target")
        require(edge["edge_id"] == edge["record_id"] + "=>" + edge["capability_id"], "Edge identity mismatch")
        require(edge["relation"] in relations, "Unknown relation role")
        require(edge["target_execution"] == "NOT_RUN" and edge["qualification"] == "PARTIAL", "Edge qualification promoted")
    admissions = data["implementation-source-admission.csv"]
    admitted = {(r["capability_id"], r["record_id"]): r for r in admissions}
    require(len(admitted) == len(admissions), "Duplicate implementation admission")
    for row in admissions:
        raw = by_source[row["record_id"]]
        require(row["input_record_sha256"] == raw["record_sha256"], "Admission source identity mismatch")
        edge = by_edge[row["edge_id"]]
        require(edge["relation"] == row["admitted_relation"], "Admission relation mismatch")
        require(edge["relation"] in ("source_component_partial_overlap", "accepted_source_behavior_partial_overlap"), "Subject/support promoted to implementation")
        value = raw["value"]
        if raw["path"].endswith("ecosystem-2026-12/capability-implementations.csv"):
            require(value["evidence_level"] == "I", "Documentation/schema/test promoted to implementation")
        else:
            require(raw["path"].endswith("ecc-v2.2.3/functional-matrix.csv"), "Nonfunctional record promoted to implementation")
            path = value["component_path"].lower()
            require(not (path.endswith((".md", ".d.ts")) or "/tests/" in path
                         or Path(path).name.startswith("test_")), "Document/type/test promoted to implementation")
            require(value["category"] not in ("skill", "agent", "command", "rule", "ci-workflow", "example", "mcp-server-definition", "schema", "research-improvement/gap"), "Procedure/subject promoted to implementation")
    required_fields = data["data-contract.json"]["normative_target_fields"]
    for cap in catalog:
        cid = cap["capability_id"]
        require(re.fullmatch(r"UCF-\d{3}", cid), "Invalid target ID")
        require(all(key in cap and cap[key] is not None for key in required_fields), "Required target field missing")
        require(cap["decision"] in DECISIONS and cap["decision_rationale"].strip(), "Invalid or unjustified decision")
        require(cap["qualification"] == "PARTIAL" and cap["target_execution"] == "NOT_RUN", "Target qualification promoted")
        require(cap["evidence_record_ids"] and set(cap["evidence_record_ids"]) <= set(by_source), "Missing target provenance")
        require(cap["test_requirements"] and cap["acceptance_criteria"], "Target has no test criteria")
        require(cap["origin_locators"]["registry"] == "source-traceability.csv", "Broken locator register")
        actual = {(cid, item["record_id"]) for item in cap["available_implementations"]}
        require(len(actual) == len(cap["available_implementations"]), "Duplicate implementation claim")
        require(actual == {key for key in admitted if key[0] == cid}, "Unadmitted or lost implementation claim")
        require(cap["milestone"] in PHASES and cap["priority"] in ("P0", "P1", "P2", "P3"), "Invalid priority/cohort")
        require(cap["decision_evidence_refs"] and set(cap["decision_evidence_refs"]) <= set(cap["evidence_record_ids"]), "Decision evidence outside target provenance")
        require(cap["decision_limitations"].strip(), "Decision limits missing")
    decisions = data["classification-decisions.csv"]
    require(len(decisions) == len(catalog) and {r["capability_id"] for r in decisions} == set(by_cap), "Decision register omission")
    for row in decisions:
        cap = by_cap[row["capability_id"]]
        for key in ("decision", "decision_rationale", "decision_limitations", "qualification", "milestone"):
            require(row[key] == cap[key], "Decision register mismatch")
        require(row["decision_evidence_refs"].split(";") == cap["decision_evidence_refs"], "Decision evidence register mismatch")
    graph = {c["capability_id"]: c["dependencies"] for c in catalog}
    visiting, done = set(), set()

    def visit(cid):
        require(cid not in visiting, "Dependency cycle")
        if cid in done:
            return
        visiting.add(cid)
        for dep in graph[cid]:
            require(dep in by_cap, "Unknown dependency")
            require(PHASES.index(by_cap[dep]["milestone"]) <= PHASES.index(by_cap[cid]["milestone"]), "Dependency in later cohort")
            visit(dep)
        visiting.remove(cid)
        done.add(cid)

    for cid in graph:
        visit(cid)
    dep_pairs = {(r["capability_id"], r["requires"]) for r in data["dependency-analysis.csv"]}
    require(dep_pairs == {(cid, dep) for cid, deps in graph.items() for dep in deps}, "Dependency register mismatch")
    source_maps = [r for r in source_records if r["path"].endswith("ecosystem-2026-12/capability-implementations.csv")]
    source_concepts = {r["value"]["capability_id"]: r["value"] for r in source_records if r["path"].endswith("ecosystem-2026-12/capability-catalog.csv")}
    for row in data["competitive-capability-matrix.csv"]:
        require(row["runtime_status"] == "NOT_RUN" and row["qualification"] == "PARTIAL", "Competitive execution promoted")
        require(row["source_observation"] in ("SOURCE_EVIDENCE_PRESENT", "NOT_OBSERVED_IN_ACCEPTED_SAMPLE"), "Unverified behavior relabeled absent")
        refs = list(filter(None, row["evidence_refs"].split(";")))
        require(row["target_contract_coverage"] == ("PARTIAL_OVERLAP_UNQUALIFIED" if refs else "NOT_ESTABLISHED"), "Source overlap promoted to full target contract")
        require(bool(row["target_delta"].strip()), "Target delta missing")
        for rid in refs:
            require(rid in by_source, "Unknown competitive evidence")
            src = by_source[rid]["value"]
            require(src["project_id"] == row["project_id"], "Competitive project mismatch")
            concept = source_concepts[src["capability_id"]]
            require(row["source_behavior"] == concept["name"] and row["source_boundary"] == concept["boundary"], "Source behavior boundary overwritten")
    ecc = [r for r in source_records if r["path"].endswith("ecc-v2.2.3/functional-matrix.csv")]
    parity = data["ecc-functional-parity.csv"]
    require({r["trace_record_id"] for r in parity} == {r["record_id"] for r in ecc} and len(parity) == len(ecc), "ECC parity source omission")
    for row in parity:
        require(row["parity_status"] == "NOT_RUN" and row["qualification"] == "PARTIAL", "ECC parity promoted")
        require(row["arexon_capability_ids"] == by_trace[row["trace_record_id"]]["target_ids"], "ECC parity target mismatch")
    topics = data["specialist-use-cases.csv"]
    ck = next(t for t in topics if t["source_path"] == "skills/ck/SKILL.md")
    require({"UCF-025", "UCF-026", "UCF-058", "UCF-076"} <= set(ck["capability_ids"].split(";")), "Context Keeper memory behavior lost")
    expected_domains = {"a11y-architect": "ui-ux", "chief-of-staff": "business", "doc-updater": "documentation", "marketing-agent": "business", "network-architect": "devops"}
    for slug, domain in expected_domains.items():
        topic = next(t for t in topics if t["source_path"] == "agents/" + slug + ".md")
        require(topic["package_family"] == domain, "Carrier prefix distorted package domain")
    require({r["capability_id"] for r in data["licensing-decision-register.csv"]} == set(by_cap), "Licensing decision omission")
    for row in data["licensing-decision-register.csv"]:
        require(row["code_reuse"].startswith("NOT_APPROVED") and row["redistribution"].startswith("BLOCKED") and row["compatibility"].startswith("PARTIAL"), "Unresolved reuse rights promoted")
        require(set(filter(None, row["rights_evidence_record_ids"].split(";"))) <= set(by_source), "Unknown rights evidence")
    for row in data["compatibility-matrix.csv"]:
        require(row["overall_compatibility"] == "NOT_RUN", "Untested compatibility promoted")
    protocol = data["benchmark-protocol.json"]
    require(protocol["execution"] == "NOT_RUN" and protocol["arexon_revision"] == "NOT_AVAILABLE", "Unexecuted benchmark promoted")
    arms, tasks = len(protocol["arms"]), protocol["tasks"]["count"]
    for stage in ("pilot", "main"):
        require(protocol[stage]["planned_attempts"] == tasks * arms * protocol[stage]["repetitions_per_task_arm"], "Benchmark denominator mismatch")
    require(protocol["main"]["paired_blocks"] == tasks * protocol["main"]["repetitions_per_task_arm"], "Benchmark pairing mismatch")
    require(summary["overall"] == "PARTIAL" and summary["target_implementation"] == "NOT_RUN", "Overall qualification promoted")
    require(summary["accepted_source_records"] == len(source_records), "Source denominator mismatch")
    require(summary["mapped_records"] == sum(r["disposition"] == "MAPPED" for r in trace), "Mapped count mismatch")
    require(summary["excluded_records"] == sum(r["disposition"] == "EXCLUDED" for r in trace), "Excluded count mismatch")
    require(summary["unique_catalog_entries"] == len(catalog), "Catalog count mismatch")
    require(summary["classifications"] == dict(Counter(c["decision"] for c in catalog)), "Decision count mismatch")
    return dict(status="PASS", scope="Frozen source/record integrity, accounting, relation/type/status/rights preservation and planning consistency",
                input_files=len(source_files), accepted_records=len(source_records), capabilities=len(catalog), edges=len(edges),
                source_implementation_examples=len(admissions), semantic_completeness="PARTIAL", runtime_parity="NOT_RUN",
                limitation="Mechanical consistency and targeted regression guards do not prove all semantic associations or rights chains.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(__file__).parent)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()
    try:
        source_files, source_records = collect(args.repo)
        result = validate(load(args.data_dir), source_files, source_records)
    except (ValueError, KeyError, OSError, StopIteration, subprocess.CalledProcessError) as error:
        parser.exit(1, "Matrix validation FAIL: " + type(error).__name__ + ": " + str(error) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
