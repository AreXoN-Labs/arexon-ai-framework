"""Render audited dispatch handoff facts for a reader.

The caller supplies a receipt produced after ProjectMemory source validation.
Keep the receipt as provenance evidence. This view gives no new authority.
"""
import argparse
import json
from pathlib import Path


def render(receipt):
    lines = ["Project handoff facts. Verify missing or stale facts at the source."]
    for fact in receipt["recovered"]:
        sources = ", ".join(pin["source_id"] for pin in fact["sources"])
        lines.append(f"{fact['id']} ({sources})\n{fact['text']}")
    for fact in receipt["stale"]:
        sources = ", ".join(fact["sources"])
        lines.append(f"{fact['id']} · stale ({sources})")
    return "\n\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    with args.receipt.open("rb") as file:
        raw = file.read(32769)
    if len(raw) > 32768:
        parser.error("handoff receipt exceeds 32768 bytes")
    print(render(json.loads(raw)), end="")
