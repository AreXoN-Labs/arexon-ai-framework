---
name: command-plan-live-safe-backfill
description: "Plan a backfill that coexists with ongoing ingestion."
license: MIT
---

# Plan a backfill that coexists with ongoing ingestion.

## Activation

Use when historical records need recomputation while current writes continue. Exclude executing a full overwrite based only on a date range.

## Preparation

Prepare the task context with `./arexon command command-plan-live-safe-backfill "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Define the historical cut, transformation version and overlap with live writes. Identify ownership of keys or partitions that both paths may touch.

2. Plan bounded batches, deterministic identities and reconciliation checkpoints. Specify conflict handling for a live correction arriving after a historical read.

3. Exercise a small owned fixture with interrupted batches and overlapping updates. Produce a repair plan with storage and rollback scope, not an unobserved live completion claim.

## Acceptance

- Live corrections cannot be silently replaced by stale historical output.
- Batch resumption and reconciliation have observable bounded checkpoints.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
