---
name: specialist-db-migration
description: "Plan and implement an owned database migration with compatibility, reconciliation and recovery evidence."
---

# Database migration

- Scope: The named schema/data transition and authorized database ownership boundary; preserve unrelated records and external consumers.

1. Compare the current and target schemas using actual versions. Identify application compatibility, constraints, data volume and the lock or downtime implications before choosing a migration sequence.
2. Define how records transform, including nulls, duplicates, invalid legacy values and foreign-key relationships. Keep a reconciliation count or invariant that can detect silent omission rather than relying only on successful SQL execution.
3. Separate planning from application. Rehearse on an approved fixture and establish the supported recovery path. A reverse script may not recover discarded data, and an untested backup is not demonstrated rollback.
4. Inject a relevant interruption or failure where practical. Verify the resulting schema and data invariants, then test affected application behavior under the supported compatibility window.

Return the migration, ownership and evidence of reconciliation/recovery. Unresolved data loss or incompatible concurrent writers blocks application, not continued preparation of a reviewable plan.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
