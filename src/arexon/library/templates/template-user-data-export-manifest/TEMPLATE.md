---
name: template-user-data-export-manifest
description: "Record a data export's population, disclosure scope and integrity."
license: MIT
---

# Record a data export's population, disclosure scope and integrity.

## Activation

Use when an authorized user-data export needs reviewable completeness and privacy evidence. Exclude sending the export or declaring universal anonymity from a local scan. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- export: {purpose, recipient_scope, source_cut, selected_population, artifact_digest}.
- fields: [{name, meaning, permitted_disclosure, transformation, uncertainty}].
- reconciliation: {included_count, excluded_count, partial_records, forbidden_markers, verification, delivery_status}.

1. Define selection and minimization before generating a candidate, preserving a reason for each excluded required field or unresolved record. Distinguish a missing observation from a legitimate empty value.

2. Reconcile actual records and verify the exported representation independently where available. Keep delivery, recipient acknowledgment and remaining reidentification risk separate from a checksum or successful parser result. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The candidate's exact population and disclosure decisions are reconstructible.
- Integrity and tested redaction do not imply delivery or complete anonymity.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
