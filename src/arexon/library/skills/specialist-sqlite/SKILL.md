---
name: specialist-sqlite
description: "Diagnose and change SQLite queries, transactions, schema and recovery behavior using the actual provider."
---

# SQLite behavior

- Scope: The SQLite database and application transaction path named in the task; inspect the actual loaded provider rather than assuming a system version.

1. Establish the schema, connection ownership, transaction mode and expected concurrency. Record the observed SQLite version and relevant provider options when those details affect the result.
2. Explain the query or state invariant before changing it. Compare plans on representative data, and distinguish an empty result from a failed or incomplete read. Parameterize values and keep schema identifiers under explicit application control.
3. For writes, test transaction boundaries, busy handling and failure cleanup. A copied database file during active writes is not automatically a valid backup; use the existing supported backup mechanism and validate recovery separately when recovery is in scope.
4. Verify constraints, integrity and the affected query on a disposable or approved fixture. Do not change journaling, durability or filesystem assumptions just to obtain a passing test.

Return exact observations, changes and unresolved provider/platform limitations. Unavailable recovery evidence remains unknown.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
