---
name: specialist-postgres-deadlock-analysis
description: "Explain a PostgreSQL deadlock using transaction edges and repair the owning lock order."
license: MIT
---

# Postgres Deadlock Analysis

## Activation
- Use when a concrete deadlock or reproducible lock cycle affects PostgreSQL work.
- Do not use for treating all long-running queries as deadlocks.

## Procedure
1. Collect the bounded deadlock or lock-wait evidence already available, including transaction boundaries and affected statement identities. Redact values that could disclose user data.
2. Build the wait-for cycle and identify the order in which each transaction acquired resources. Separate a genuine cycle from a one-way long wait or an unrelated slow query.
3. Choose a repair at the owning boundary: consistent acquisition order, shorter transaction scope, a different atomic operation or a justified schema change. Do not simply increase timeouts or retry indefinitely while preserving the same cycle.
4. Reproduce the original schedule and a relevant neighboring path on an approved fixture. Verify both the absence of the targeted cycle and preservation of the business invariant. Record remaining contention and the possibility of other cycles rather than claiming universal deadlock freedom.

## Acceptance
- The original transaction cycle is explained with concrete lock-order evidence.
- A controlled concurrency test verifies the repair without weakening the protected data invariant.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
