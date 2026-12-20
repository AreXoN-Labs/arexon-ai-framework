---
name: specialist-toml-config-editing
description: "Edit TOML configuration while preserving table and scalar meaning."
license: MIT
---

# Edit TOML configuration while preserving table and scalar meaning.

## Activation

Use when a TOML file needs a scoped configuration change. Do not use for treating dotted keys, arrays of tables and ordinary tables as interchangeable. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect the application's supported TOML parser and schema. Identify the full key path and whether the target is a table, inline table or array-of-table entry before editing text.

2. Preserve string quoting, numeric types and date-time interpretation deliberately. A value that looks like a version or identifier may need to remain a string rather than becoming a number.

3. Use an available supported editor and retain unrelated comments when its round-trip behavior permits. Detect duplicate definitions and conflicting table declarations instead of choosing whichever occurrence is easiest to replace.

4. Parse the candidate and compare the application's effective configuration for the changed path and neighboring entries. Report comment-formatting losses separately from semantic correctness and do not restart services as part of a data-only edit.

## Acceptance

- Changed and untouched key paths retain their intended typed values.
- Duplicate definitions and table-shape conflicts are rejected explicitly.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
