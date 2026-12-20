---
name: command-size-connection-pool
description: "Size a database pool without hiding queueing or transaction leaks."
license: MIT
---

# Size a database pool without hiding queueing or transaction leaks.

## Activation

Use when a measured workload suffers pool saturation or excess connections. Exclude increasing limits without database capacity evidence.

## Preparation

Prepare the task context with `./arexon command command-size-connection-pool "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin request concurrency, connection lifetime and database constraints. Measure queue wait separately from query execution and identify leaked transactions or cursors.

2. Choose a bounded pool and acquisition timeout consistent with the actual workload. Keep cancellation and release ownership explicit on successful and failed operations.

3. Exercise saturation, dependency failure and shutdown using the existing load seam. Report throughput, latency and rejected work without discarding failed requests from the denominator.

## Acceptance

- Pool limits and wait behavior match tested database capacity.
- Failure and cancellation cannot leak checked-out connections.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
