"""Read-only privacy preview for a host-supplied publication inventory."""

import hashlib
import re

from arexon.contracts.validation import canonical, identity, require, strict_json
from arexon.performance.evaluation import MAX_BYTES, privacy_scan


_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
_VIEWS = ("OUTGOING_CONTENT", "OUTGOING_HISTORY")


def _inventory(entries):
    require(type(entries) is list and len(entries) <= 4096,
            "INVALID_INPUT publication inventory")
    seen = set()
    for entry in entries:
        require(type(entry) is dict and set(entry) == {"view", "subject_digest", "byte_digest"},
                "INVALID_INPUT inventory entry")
        require(type(entry["view"]) is str and entry["view"] in _VIEWS,
                "INVALID_INPUT inventory view")
        for field in ("subject_digest", "byte_digest"):
            value = entry[field]
            require(type(value) is str and _DIGEST.fullmatch(value),
                    "INVALID_INPUT inventory digest")
        key = (entry["view"], entry["subject_digest"])
        require(key not in seen, "CONFLICT duplicate inventory subject")
        seen.add(key)
    return strict_json(canonical(entries))


def preview_publication(*, inventory, expected_inventory_digest, destination_digest,
                        read_exact, complete_views, canaries=(), is_cancelled=lambda: False):
    """Scan every bound object without retaining bytes, paths, or matched strings.

    The host inventories the outgoing content and newly reachable history and
    attests which views it enumerated completely. The result always requires
    manual review and grants no right to publish.
    """
    entries = _inventory(inventory)
    inventory_digest = identity(entries)
    require(inventory_digest == expected_inventory_digest, "DRIFT publication inventory")
    require(type(destination_digest) is str and _DIGEST.fullmatch(destination_digest),
            "INVALID_INPUT destination identity")
    require(callable(read_exact) and callable(is_cancelled), "INVALID_INPUT preview callbacks")
    require(type(complete_views) is tuple and len(complete_views) <= len(_VIEWS)
            and all(type(view) is str and view in _VIEWS for view in complete_views)
            and len(set(complete_views)) == len(complete_views),
            "INVALID_INPUT inventory coverage")
    privacy_scan(b"", canaries=canaries)

    rows = []
    interrupted = False
    for entry in entries:
        if is_cancelled():
            interrupted = True
            break
        try:
            raw = read_exact(dict(entry))
        except OSError:
            raw = None
        result = dict(entry, status="UNAVAILABLE", findings=[])
        if type(raw) is bytes and len(raw) <= MAX_BYTES:
            observed = "sha256:" + hashlib.sha256(raw).hexdigest()
            if observed != entry["byte_digest"]:
                result["status"] = "DRIFT"
            else:
                findings = privacy_scan(raw, canaries=canaries)["findings"]
                result.update(status="FINDINGS" if findings else "SCANNED", findings=findings)
        rows.append(result)

    interrupted = interrupted or is_cancelled()
    complete = (not interrupted and set(complete_views) == set(_VIEWS)
                and all(row["status"] in ("SCANNED", "FINDINGS") for row in rows))
    findings = any(row["findings"] for row in rows)
    return {
        "status": "BLOCKED" if findings else "REVIEW_REQUIRED" if complete else "INCOMPLETE",
        "inventory_digest": inventory_digest,
        "destination_digest": destination_digest,
        "complete": complete,
        "interrupted": interrupted,
        "scanned": sum(row["status"] in ("SCANNED", "FINDINGS") for row in rows),
        "total": len(entries),
        "entries": rows,
        "publication": "NOT_PERFORMED",
    }
