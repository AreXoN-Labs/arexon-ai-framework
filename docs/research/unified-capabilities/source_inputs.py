#!/usr/bin/env python3
"""Read frozen accepted public research records from Git; never execute them."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess

BASE = "dbbf23a95dd5f9a1418d12312e875de5d20cd713"
ROOT_FILES = {"README.md", "ROADMAP.md", "CHANGELOG.md", "AGENTS.md", "CONTRIBUTING.md",
              "SECURITY.md", "CODE_OF_CONDUCT.md", "LICENSE", ".gitignore", "banner.png"}
QUALIFIER_FIELDS = ("category", "documented", "implemented", "verified", "uncertainty", "qualification",
                    "runtime_status", "licensing", "limitations", "result", "limit", "scope", "test_evidence",
                    "declared_license", "license", "declaration", "license_evidence", "status", "conclusion", "source_commit")


def canonical_hash(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def collect(repo, base=BASE):
    """Use immutable commit objects, independent of modified worktree/index files."""
    if base != BASE:
        raise ValueError("Unapproved input revision")

    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    files, records = [], []
    for entry in git("ls-tree", "-rz", "--full-tree", base).split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        name = name.decode()
        if not (name in ROOT_FILES or name.startswith(("docs/", ".github/"))):
            continue
        raw = git("show", base + ":" + name)
        blob = b"blob " + str(len(raw)).encode() + b"\0" + raw
        if hashlib.sha1(blob).hexdigest() != oid:
            raise ValueError("Input Git blob mismatch: " + name)
        file_id = "INPUT-" + str(len(files) + 1).zfill(3)
        digest = hashlib.sha256(raw).hexdigest()
        files.append(dict(input_id=file_id, path=name, accepted_revision=base, git_blob=oid,
                          sha256=digest, bytes=len(raw)))

        def add(locator, value, unit, original=""):
            records.append(dict(record_id=file_id + "::" + locator, input_id=file_id, path=name,
                                locator=locator, kind=unit, original_id=original,
                                record_sha256=canonical_hash(value), value=value))

        if name.endswith(".csv"):
            for index, row in enumerate(csv.DictReader(io.StringIO(raw.decode())), 1):
                original = next((row[key] for key in ("feature_id", "mapping_id", "evidence_id", "verification_id",
                                                     "file_id", "capability_id", "project_id") if row.get(key)), "")
                add("record/" + str(index), row, "csv_record", original)
        elif name.endswith(".json"):
            obj = json.loads(raw)
            if isinstance(obj, list):
                for index, value in enumerate(obj):
                    add("/" + str(index), value, "json_record")
            else:
                for key, value in obj.items():
                    add("/" + key.replace("~", "~0").replace("/", "~1"), value, "json_member")
        elif name.endswith(".md"):
            lines = raw.decode().splitlines()
            boundaries = sorted({0, len(lines)} | {i for i, line in enumerate(lines) if re.match(r"^#{1,6} ", line)})
            for start, end in zip(boundaries, boundaries[1:]):
                value = "\n".join(lines[start:end])
                if value.strip():
                    add(f"lines/{start + 1}-{end}", value, "document_section")
            if name in ("README.md", "ROADMAP.md", "docs/planning/stages-01-06.md"):
                for index, line in enumerate(lines, 1):
                    if line.startswith("|") and not re.fullmatch(r"[| :\-]+", line):
                        add("table-line/" + str(index), line, "planned_requirement_row")
        else:
            add("file", dict(sha256=digest, bytes=len(raw)), "supporting_file")
    return files, records


def inherited_qualifiers(record):
    value = record["value"]
    if isinstance(value, dict):
        return {key: value[key] for key in QUALIFIER_FIELDS if value.get(key)}
    return {"scope": "Documented requirement/constraint/history only; no implementation claim."}
