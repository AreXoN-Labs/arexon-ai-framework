---
name: command-repair-node-backpressure
description: "Repair a Node pipeline that outruns its consumer."
license: MIT
---

# Repair a Node pipeline that outruns its consumer.

## Activation

Use when Node streaming work buffers unbounded data or acknowledges chunks too early. Exclude buffering a known small value with no streaming contract.

## Preparation

Prepare the task context with `./arexon command command-repair-node-backpressure "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Reproduce the problem with a deliberately slow owned sink. Record writable capacity, pending transforms and the actual completion owner for each pipeline stage.

2. Honor backpressure and tie asynchronous transform acknowledgment to completed processing. Use the existing pipeline mechanism rather than collecting the whole stream in a hidden array.

3. Exercise malformed midstream data, early consumer exit and normal end-of-stream. Verify output ordering, bounded pending work and final error propagation across stages.

## Acceptance

- Slow consumption cannot grow the tested pending queue without bound.
- Every failed or cancelled stage prevents false successful finalization.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
