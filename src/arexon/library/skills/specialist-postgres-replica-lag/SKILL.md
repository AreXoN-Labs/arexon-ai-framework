---
name: specialist-postgres-replica-lag
description: "Measure replica lag and choose read behavior from explicit freshness requirements."
license: MIT
---

# Postgres Replica Lag

## Activation
- Use when a PostgreSQL replica serves reads or supports recovery with bounded staleness needs.
- Do not use for assuming every replica is current because its connection succeeds.

## Procedure
1. Define the required freshness in terms the reader can observe, such as a committed operation or source position. Wall-clock delay and replay position are different signals and should not be substituted without justification.
2. Inspect available receive/replay progress, long-running queries and workload pressure on the actual deployment. Separate transport delay from apply delay and identify unavailable observations.
3. Test a write followed by a replica read using the application's real routing path in an approved fixture. Include failover, interrupted replication and a query that delays replay; document whether the application waits, rejects, uses a qualified primary path or serves explicitly stale data.
4. Evaluate any response against the original consistency requirement. Do not silently route to a different region or primary with different authority and cost. Report unobserved durability or failover behavior separately from ordinary read freshness.

## Acceptance
- A known committed fixture is either visible at the replica or triggers the declared stale-read response.
- Receive/apply lag and routing decisions have observable evidence and explicit missing counters.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
