---
name: specialist-postgres-online-indexing
description: "Plan a PostgreSQL index change with live-writer, validity and cleanup checks."
license: MIT
---

# Postgres Online Indexing

## Activation
- Use when a PostgreSQL index must change while application traffic continues.
- Do not use for index selection without an intended schema change.

## Procedure
1. Capture the table size, write workload, current indexes and actual server version. Identify the queries the proposed index should improve and the write or storage cost it adds.
2. Choose a supported online or maintenance-window path from the deployment constraints. Check transaction restrictions, lock acquisition and cancellation behavior for the actual server instead of assuming every index operation can run inside the migration framework's usual transaction.
3. Rehearse contention, interruption and duplicate index definitions on an approved fixture. Inspect index validity and ownership after failure; the absence of a successful command result does not imply no partial index remains.
4. Compare representative plans and workload effects after completion. Preserve a safe cleanup plan for invalid or redundant owned indexes, and do not drop the old index until dependent consumers and rollback requirements are accounted for.

## Acceptance
- The new index is valid and improves its declared query path under representative conditions.
- Interrupted creation and cleanup preserve live-writer safety and leave no unexplained owned index state.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
