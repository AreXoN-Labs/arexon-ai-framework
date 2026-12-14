---
name: specialist-csv-dialect-intake
description: "Parse CSV with an explicit dialect and value contract."
license: MIT
---

# Parse CSV with an explicit dialect and value contract.

## Activation

Use when a supplied CSV has uncertain delimiter, quoting or encoding. Do not use for guessing schema from one convenient row and coercing all values automatically. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect a bounded byte sample and the receiving system's contract. Treat encoding, delimiter, quote rules and newline handling as separate decisions instead of assuming comma-separated UTF-8 data.

2. Parse with the available standard or project reader using explicit settings. Exercise quoted delimiters, embedded newlines and a trailing empty field before trusting inferred column counts.

3. Keep identifiers and raw text distinct from numbers or dates until their interpretation is established. Report malformed rows with locations and preserve the original input instead of silently shifting columns.

4. Reconcile total logical records and representative field values. If a repair is requested, produce a separate normalized candidate with the chosen dialect and rejected-row policy recorded for repeatability.

## Acceptance

- Logical rows and field boundaries survive independent parsing.
- Ambiguous encoding, coercion and malformed records are visible rather than silently repaired.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
