---
name: specialist-backfill-planning
description: "Prepare a bounded data backfill that coexists safely with live ingestion."
license: MIT
---

# Backfill Planning

## Activation
- Use when historical partitions or corrected transformations require reprocessing.
- Do not use for an unrestricted rewrite of a live dataset without ownership.

## Procedure
1. Define the historical range, source snapshot and transformation version. Estimate record volume, read cost and destination contention from available measurements; state which values are assumptions rather than inventing throughput.
2. Identify overlap with live ingestion and choose an ordering or version rule. A backfill must not replace a newer live correction merely because its job finished later; use stable keys, expected versions or isolated generations.
3. Partition work into resumable units with explicit completion evidence. Keep failed units in the denominator, preserve operation identities across a legitimate retry and bound concurrency against the existing ingestion workload.
4. Reconcile keys, totals and representative values before publishing each completed unit. Provide a stop condition and recovery path for source drift or resource pressure. Do not declare the entire range complete while quarantined partitions remain unresolved.

## Acceptance
- Backfill and live-update fixtures preserve the newest permitted record version.
- Every requested partition has completed, failed or blocked evidence and reconciled output totals.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
