---
name: specialist-postgres
description: "Diagnose and change PostgreSQL queries, transactions and database interfaces with explicit concurrency semantics."
---

# PostgreSQL behavior

- Scope: The requested database operation, its schema and application transaction contract; do not broaden to server administration incidentally.

1. Identify the actual server and client versions, data distribution and access path relevant to the task. Inspect the existing query and indexes before proposing another index or server setting.
2. Define consistency and ownership requirements. Consider transaction isolation, locks and concurrent updates when the operation reads then writes; a successful single-client query does not prove race safety.
3. Compare query plans with representative parameters. Distinguish planner estimates from observed execution, and account for cache and dataset differences when measuring an improvement.
4. Test constraints, null behavior, duplicate effects and failure cleanup where applicable. Keep migrations and destructive maintenance under their own scoped plan; do not run production analysis with mutation or heavy locking as a hidden side effect.

Return the query or code change, observed plan/results and environment limits. Unknown privileges, replica lag or concurrency behavior must remain explicit rather than becoming an assumed guarantee.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
