#!/usr/bin/env python3
"""Validate research register consistency; never execute acquired source."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(root, source_cache=None):
    def data(name):
        return json.loads((root / name).read_text())

    def rows(name):
        with (root / name).open(newline="") as handle:
            return list(csv.DictReader(handle))

    sources = data("source-provenance.json")
    evidence = rows("evidence-register.csv")
    mappings = rows("capability-implementations.csv")
    catalog = rows("capability-catalog.csv")
    projects = rows("project-inventory.csv")
    summary = data("research-summary.json")
    by_source = {item["id"]: item for item in sources}
    by_evidence = {item["evidence_id"]: item for item in evidence}
    by_capability = {item["capability_id"]: item for item in catalog}
    require(len(by_source) == len(sources), "Duplicate source ID")
    require(len(by_evidence) == len(evidence), "Duplicate evidence ID")
    require(len(by_capability) == len(catalog), "Duplicate capability ID")
    require(len({m["mapping_id"] for m in mappings}) == len(mappings), "Duplicate mapping ID")
    require(len({p["project_id"] for p in projects}) == len(projects), "Duplicate project ID")
    project_ids = {p["project_id"] for p in projects}
    source_text = {}
    for source in sources:
        require(re.fullmatch(r"[0-9a-f]{40}", source["head_sha"]), "Invalid source SHA")
        require(source.get("logical_project", source["id"]) in project_ids, "Unknown source project")
    for item in evidence:
        source = by_source[item["source_id"]]
        require(item["sha"] == source["head_sha"], "Evidence revision mismatch")
        require(item["project_id"] == source.get("logical_project", source["id"]), "Evidence project mismatch")
        expected = f'https://github.com/{source["repository"]}/blob/{source["head_sha"]}/{item["path"]}'
        require(item["source_url"] == expected + ("#L1" if int(item["lines"]) else ""), "Evidence URL mismatch")
        require(re.fullmatch(r"[0-9a-f]{64}", item["sha256"]), "Invalid content digest")
        if source_cache:
            base = source_cache.resolve()
            path = (base / item["source_id"] / "files" / item["path"]).resolve()
            require(path.is_relative_to(base), "Source path leaves cache")
            raw = path.read_bytes()
            require(len(raw) == int(item["bytes"]), "Source byte size mismatch")
            require(hashlib.sha256(raw).hexdigest() == item["sha256"], "Source content mismatch")
            blob = b"blob " + str(len(raw)).encode() + b"\0" + raw
            require(hashlib.sha1(blob).hexdigest() == item["blob_sha"], "Git blob mismatch")
            text = raw.decode("utf-8")
            require(len(text.splitlines()) == int(item["lines"]), "Source line count mismatch")
            source_text[item["evidence_id"]] = text.splitlines()
    for mapping in mappings:
        item = by_evidence[mapping["evidence_id"]]
        require(mapping["capability_id"] in by_capability, "Unknown capability")
        require(mapping["project_id"] == item["project_id"], "Mapping project mismatch")
        require(mapping["source_id"] == item["source_id"], "Mapping source mismatch")
        require(mapping["source_sha"] == item["sha"], "Mapping revision mismatch")
        require(mapping["source_path"] == item["path"], "Mapping path mismatch")
        require(mapping["evidence_level"] in ("D", "I", "S", "T"), "Invalid evidence level")
        require(mapping["qualification"] == "PARTIAL", "Unqualified runtime promoted")
        require(mapping["runtime_status"] == "NOT_RUN", "Unexecuted test promoted")
        line = int(mapping["line"])
        require(0 < line <= int(item["lines"]), "Invalid line locator")
        require(mapping["source_url"] == item["source_url"].split("#", 1)[0] + f"#L{line}", "Mapping URL mismatch")
        if source_cache:
            require(mapping["locator"] in source_text[item["evidence_id"]][line - 1], "Missing source locator")
    for capability in catalog:
        matches = [m for m in mappings if m["capability_id"] == capability["capability_id"]]
        require(matches, "Unmapped capability")
        require(capability["mapping_ids"].split(";") == [m["mapping_id"] for m in matches], "Capability mapping mismatch")
        require(set(capability["source_projects"].split(";")) == {m["project_id"] for m in matches}, "Capability project mismatch")
    for project in projects:
        require(project["status"] == "PARTIAL", "Project qualification promoted")
        require(int(project["source_files_selected"]) == sum(e["project_id"] == project["project_id"] for e in evidence), "Project count mismatch")
        path = (root / project["profile"]).resolve()
        require(path.is_relative_to(root.resolve()) and path.is_file(), "Invalid project profile")
    for key, actual in (("logical_projects", len(projects)), ("repositories", len(sources)),
                        ("selected_files", len(evidence)), ("unique_capability_concepts", len(catalog)),
                        ("capability_mappings", len(mappings)),
                        ("selected_source_bytes", sum(int(e["bytes"]) for e in evidence))):
        require(summary[key] == actual, "Summary count mismatch: " + key)
    require(summary["status"] == "PARTIAL", "Overall qualification promoted")
    return {"status": "PASS", "scope": "Register structure" + (" and selected source bytes/locators" if source_cache else " only"),
            "projects": len(projects), "repositories": len(sources), "files": len(evidence),
            "capabilities": len(catalog), "mappings": len(mappings),
            "semantic_completeness": "PARTIAL", "external_execution": "NOT_RUN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(__file__).parent)
    parser.add_argument("--source-cache", type=Path)
    args = parser.parse_args()
    try:
        result = validate(args.data_dir, args.source_cache)
    except (ValueError, KeyError, OSError, UnicodeError) as error:
        parser.exit(1, f"Research validation FAIL: {type(error).__name__}: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
