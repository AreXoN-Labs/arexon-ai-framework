# Memory and recovery architecture

C06 provides project-scoped state, not one global unstructured memory vault. Separate
raw transcripts, user decisions, verified/uncertain derived facts, source snapshots,
task state, effect records and checkpoint manifests (ADRs 004/010/017). Semantic
search/graphs/multi-device sync are optional later stores behind the same provenance,
access and deletion contracts. No memory daemon, learning observer or sync starts
by default. MVP persists inspectable task/evidence records; it does not implement
full semantic memory, crash-qualified workflow replay or external-effect restoration.

## Checkpoint contract

A generation records schema/runtime/source/config/package/client identities, task
step and ownership, captured/excluded state, artifact digests/lengths, effect status,
retention policy and completeness. Distinguish file snapshot, transcript bookmark,
workflow checkpoint and external-effect reconciliation. A RAM object or copied
transcript is not a crash-durable execution checkpoint.

Publication protocol (proposed; future fault injection must qualify every boundary):

1. Reserve an operation/generation and ownership fence in a short SQLite transaction.
   Do not hold database locks while waiting for a model, network or approval.
2. Write owned temporary artifact bytes within the target filesystem; compute digest
   from the same bytes, flush/synchronize and validate expected source identities.
3. Rename to immutable owned content identity and synchronize directory metadata
   where the qualified platform supports it. Unsupported durability semantics stop
   a power-loss-durability claim; they are not silently treated as success.
4. In a new transaction, compare expected project generation/fence and source/config
   identities, validate final artifacts, then publish the complete manifest/reference
   and advance the eligible generation. Only a complete valid generation may resume.
5. On restart, revalidate referenced artifacts and current access/source identities.
   A complete prior generation is eligible only in its declared scope. Partial or
   corrupt generations stay ineligible with explicit diagnosis/reconciliation.

| Interruption/concurrency point | Recovery behavior |
| --- | --- |
| Before artifact completion | Incomplete temp has no eligible reference; preserve diagnostic metadata and safely reconcile owned files |
| After final rename, before DB commit | Orphan artifact may exist; no successful checkpoint claim; later GC uses references, leases, retention and ownership |
| DB commit fails or fence changed | No new eligible generation; never overwrite another writer's work or replay its effects |
| Manifest committed but artifact missing/corrupt | Fail integrity and resume gate; do not invent a complete checkpoint |
| Source/config/permission changed | Invalidate affected current context/checks/approval; reuse only compatible unaffected evidence |
| External action acknowledgment unknown | Query/reconcile by stable operation ID where supported; otherwise stop for an explicit scoped decision, never blind retry |

Atomic SQLite commit does not include external files/services. SQLite locking and
FULL synchronization require actual filesystem qualification; multiple CLI launches
can race even if each uses a single process. Leases alone are insufficient: expected
versions and fences reject stale writers, and externally executed operations need
cooperative fencing/idempotency or an explicit unsupported/reconciliation outcome.

## Retention and deletion

Keep project identities and permission scope on every query, cache and derived fact.
Deletion inventories database payloads, journals, artifact copies, summaries,
embeddings, backups, logs, exports and downstream lineage. Tombstones invalidate
current verification requiring removed content. Database row deletion is not secure
erasure: free pages, filesystem snapshots, storage devices and external copies can
retain bytes. SQLite secure_delete/VACUUM or a future encrypted store require exact
backend qualification and cannot promise forensic deletion of everything. Secret
values are excluded from retained evidence in the first place.

Migrations are explicit versioned plans, preserve originals and owned receipts,
reject unsupported schemas and never import private/global state automatically.
Application binary rollback does not imply project-schema downgrade or reversal of
external effects. Backups have independent retention and restore-access controls.
Recovery tests must inject crashes, fsync/rename/commit errors, concurrent writes,
missing artifacts and source revocation; no proposed property is marked PASS now.
