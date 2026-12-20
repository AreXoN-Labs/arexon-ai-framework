---
name: procedure-backend-transaction-repair
description: "Repair a backend operation whose partial writes violate an invariant."
license: MIT
---

# Repair a backend operation whose partial writes violate an invariant.

## Activation

Use when an application operation leaves inconsistent persisted state after failure. Exclude weakening isolation or assuming every database statement can share one atomic transaction. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. State the business invariant and identify every write and external effect in the operation. Separate database-transaction membership from callbacks or remote work that cannot be rolled back by that transaction.

2. Reproduce a failure between meaningful writes using an owned fixture and the actual supported provider. Locate the transaction owner and preserve existing concurrency and expected-version checks.

3. Implement the smallest valid transaction or reconciliation boundary. Move external effects to an existing supported post-commit mechanism when appropriate; do not invent a durable outbox merely by buffering a callback in memory.

4. Test normal completion, rollback and an ambiguous acknowledgment after commit. Inspect stored records independently and retain uncertain external effects rather than blindly executing the entire operation again.

## Acceptance

- Persisted records satisfy the declared invariant on covered termination paths.
- Committed, rolled-back and externally uncertain effects remain distinguishable.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
