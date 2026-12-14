---
name: specialist-cdc-reconciliation
description: "Reconcile change-data-capture events with a destination snapshot and identify lost changes."
license: MIT
---

# Cdc Reconciliation

## Activation
- Use when a CDC stream and target replica disagree or need initial consistency checks.
- Do not use for generic event processing without a replicated source table.

## Procedure
1. Identify the source transaction boundary, event position and snapshot cut. Determine which operations represent inserts, updates and deletes, and whether event order is guaranteed per key, partition or transaction.
2. Choose a comparison scope that can be observed consistently. Compare keyed source and target records at a compatible cut, not arbitrary wall-clock snapshots that are expected to differ during replication lag.
3. Handle duplicate delivery, missing tombstones, primary-key changes and transactions spanning multiple records. Preserve source positions in reconciliation output so an operator can distinguish ingestion gaps from transformation defects.
4. Repair through an explicit owned backfill or replay plan. Verify that corrected records do not overwrite newer target changes, then repeat the same scoped reconciliation. Unknown source retention or unavailable positions must remain a named completeness limitation.

## Acceptance
- A controlled missing update or delete is detected with its source position and affected key.
- Repair preserves newer changes and produces a reconciled comparison at a declared cut.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
