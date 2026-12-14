---
name: specialist-serialization-evolution
description: "Version serialized application data deliberately. Use when application messages or saved objects evolve fields and variants."
license: MIT
---

# Version serialized application data deliberately

## Activation

Use when application messages or saved objects evolve fields and variants. Do not use for inventing a universal serialization framework for one stable internal structure.

## Procedure

1. Identify existing producers, consumers and persisted versions before changing the shape. Separate reader compatibility, writer compatibility and the possibility that old data must round-trip without losing unknown information.

2. Define defaults and missing-field behavior from domain meaning. A default zero or empty list must not conceal a missing required observation or silently change an older record state.

3. Introduce discriminators or explicit versions where variants cannot be interpreted safely from structure alone. Keep migration steps attributable and avoid repeatedly applying a non-idempotent migration.

4. Exercise oldest supported, current, malformed and future-shaped payloads through the real parser. Verify exact preservation where promised and explicit rejection where an unsupported variant cannot be interpreted honestly.

## Variant and failure path

Ignoring unknown fields can aid compatibility but destroys them when an old reader writes the object back. Test the read-modify-write path separately if preserving future metadata is part of the contract.

## Acceptance

- Supported historical records retain their meaning through parsing and writing.
- Unsupported versions and missing required information cannot be relabeled as current complete records.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
