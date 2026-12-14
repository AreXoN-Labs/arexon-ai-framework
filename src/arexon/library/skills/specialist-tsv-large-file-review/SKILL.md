---
name: specialist-tsv-large-file-review
description: "Inspect large tabular text within bounded memory."
license: MIT
---

# Inspect large tabular text within bounded memory.

## Activation

Use when a large TSV needs schema, count or anomaly inspection. Do not use for loading the entire file into memory for a small summary. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Determine the actual delimiter and record framing, including whether quoted tabs or embedded newlines are supported. Choose a streaming parser compatible with that contract before counting physical lines.

2. Accumulate only the requested statistics, bounded samples and explicit anomaly counts. Keep row indices or byte locators useful for investigation without retaining every sensitive raw record.

3. Track malformed rows, decode failures and truncated input separately from valid empty cells. If random sampling is used, record its seed and sampling unit rather than calling an early prefix representative.

4. Reconcile a small known fixture and an independently counted subset. Report scanned versus total coverage when interrupted, and do not infer whole-file integrity merely because a bounded summary completed quickly.

## Acceptance

- Memory use follows the declared bounded accumulators and sample policy.
- Counts distinguish complete logical records from malformed or unscanned input.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
