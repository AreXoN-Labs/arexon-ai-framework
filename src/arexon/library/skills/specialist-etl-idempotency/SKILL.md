---
name: specialist-etl-idempotency
description: "Make an ETL write repeatable without duplicated records or concealed partial effects."
license: MIT
---

# Etl Idempotency

## Activation
- Use when a batch pipeline may rerun after failure or uncertain acknowledgement.
- Do not use for read-only queries with no published output or mutation.

## Procedure
1. Identify the publication unit, destination key and effect boundary. Determine whether reruns replace a complete partition, merge stable record keys or append a new immutable generation; these choices require different replay rules.
2. Choose an operation identity derived from the logical batch and relevant source versions. Preserve that identity across retries, but reject reuse when transformation inputs or expected output semantics change.
3. Stage and validate output before publication where the destination supports it. Reconcile a timed-out write against actual committed state; a missing acknowledgement does not prove that the destination remained unchanged.
4. Inject failure before publication, during a partial write and after commit but before acknowledgement. Compare final keys, totals and receipts with a clean single run. If the destination cannot distinguish committed from unknown state, stop automatic replay and expose reconciliation work.

## Acceptance
- Repeating the same logical batch produces no additional published records or generations.
- An interrupted write is reconciled explicitly, and changed inputs cannot reuse the old operation identity.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
