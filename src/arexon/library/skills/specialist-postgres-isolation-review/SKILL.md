---
name: specialist-postgres-isolation-review
description: "Test whether PostgreSQL transaction isolation preserves a concrete concurrent business invariant."
license: MIT
---

# Postgres Isolation Review

## Activation
- Use when read-modify-write transactions may race in PostgreSQL.
- Do not use for single-reader query formatting with no shared invariant.

## Procedure
1. Describe the invariant using records and allowed transitions, then identify the reads and writes that can overlap. Do not select an isolation level solely from its name.
2. Construct explicit interleavings for concurrent transactions, including retries, missing rows and predicate-based decisions. Determine whether row locks, constraints, atomic statements or stronger isolation own the invariant.
3. Execute the schedule on an approved fixture with the actual isolation configuration. Capture which transaction committed, blocked, failed or required retry, rather than judging safety from a final row count alone.
4. Design retry handling around the full logical operation and its external effects. A serialization failure can justify retry only when the operation's side effects and identity support it. Report untested interleavings and avoid assuming that an application-level check prevents all concurrent violations.

## Acceptance
- A controlled concurrent schedule either preserves the invariant or produces the declared retryable rejection.
- Retries retain logical identity and do not duplicate external or already committed effects.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
