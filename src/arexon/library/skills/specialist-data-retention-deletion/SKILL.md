---
name: specialist-data-retention-deletion
description: "Trace and execute a scoped dataset deletion plan across derived storage and retained copies."
license: MIT
---

# Data Retention Deletion

## Activation
- Use when an owned dataset or subject scope has a defined retention/deletion request.
- Do not use for a legal determination of retention periods or uncontrolled external copies.

## Procedure
1. Identify the requested records, applicable owner policy and stores that actually contain them. Include derived tables, indexes, caches, exports and backups while distinguishing material the project can delete from copies outside its control.
2. Build a deletion or expiration plan with exact identifiers and expected versions. Define how shared aggregates, tombstones and immutable snapshots are handled; removing a catalog entry does not prove the underlying values disappeared.
3. Rehearse the plan on synthetic linked records. Verify that deletion invalidates derived claims and prevents an old cache or restore path from reintroducing withdrawn data without a current policy decision.
4. Record completed stores, unresolved copies and the evidence boundary without retaining the deleted payload in the deletion log. If a required store cannot be located or safely reconciled, report partial completion rather than certifying erasure.

## Acceptance
- Scoped fixtures disappear from owned live stores and dependent indexes or claims are invalidated.
- The report distinguishes completed deletion from retained backups and uncontrollable external copies.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
