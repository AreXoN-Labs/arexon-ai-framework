---
name: specialist-db-connection-pooling
description: "Size and test a database connection pool without hiding queueing or leaking transaction state."
license: MIT
---

# Db Connection Pooling

## Activation
- Use when a database client pool is causing waits, exhaustion or state leakage.
- Do not use for increasing connection counts without an observed workload constraint.

## Procedure
1. Measure request concurrency, connection hold time, database capacity and queue wait separately. Distinguish slow database work from callers retaining idle connections or waiting inside transactions.
2. Inspect connection acquisition timeouts, cancellation and ownership in the actual client. Reused sessions must not carry unintended transaction state, role changes or temporary configuration into another logical request.
3. Exercise saturation, a failed transaction, cancelled acquisition and a broken connection using an approved fixture. Verify cleanup and that a returned connection is safe for its next borrower rather than merely present in the pool.
4. Compare a small set of bounded pool/queue settings against latency and database load. More connections may amplify contention, so report tail waits and rejected requests alongside throughput. Preserve existing permission boundaries and do not mask leaks with an unbounded pool.

## Acceptance
- Cancelled or failed borrowers return no unsafe session state to later requests.
- Saturation tests expose queue delay, rejection and database load under a bounded configuration.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
