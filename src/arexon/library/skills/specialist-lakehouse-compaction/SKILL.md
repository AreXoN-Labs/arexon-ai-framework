---
name: specialist-lakehouse-compaction
description: "Plan table-file compaction without changing snapshot semantics or deleting live data."
license: MIT
---

# Lakehouse Compaction

## Activation
- Use when many small immutable data files are harming a lakehouse read workload.
- Do not use for ordinary database vacuuming or arbitrary object deletion.

## Procedure
1. Inspect the actual table format, snapshot model and file ownership. Separate data-file compaction from metadata cleanup and obsolete-snapshot expiration; these operations have different readers, retention risks and recovery paths.
2. Measure representative scan planning, file counts and bytes read before selecting a target layout. Avoid choosing a file-size target solely from a generic recommendation when partitions or query selectivity make it unsuitable.
3. Prepare rewritten files under a new generation and validate row identity, schema and partition values. Publish through the table format's supported commit mechanism, preserving readers that still reference an older snapshot.
4. Exercise a competing writer and an interrupted rewrite in an approved fixture. Confirm that uncommitted outputs can be identified without deleting committed files. Expire old snapshots only under an explicit retention decision, not as an automatic side effect of compaction.

## Acceptance
- Compacted and original snapshots have equivalent declared rows and schema.
- Concurrent commits and interrupted rewrites retain valid reader snapshots and identifiable orphan outputs.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
