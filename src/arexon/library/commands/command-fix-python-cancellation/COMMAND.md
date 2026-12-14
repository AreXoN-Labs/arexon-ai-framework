---
name: command-fix-python-cancellation
description: "Repair cancellation that leaves Python asynchronous work running."
license: MIT
---

# Repair cancellation that leaves Python asynchronous work running.

## Activation

Use when an asyncio operation survives its owner cancellation. Exclude synchronous performance tuning.

## Preparation

Prepare the task context with `./arexon command command-fix-python-cancellation "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Locate the caller cancellation boundary, owned tasks and cleanup awaits. Reproduce cancellation while work is pending and record which task or resource survives.

2. Repair the owning task-group or explicit join boundary. Preserve CancelledError propagation and keep shielding limited to bounded cleanup that cannot safely be interrupted.

3. Exercise cancellation before acquisition, during work and during finalization. Observe remaining owned tasks and verify a successful normal call still produces the intended result.

## Acceptance

- Cancelled operations release owned resources without unobserved background failures.
- Normal completion and partial-result semantics remain intact.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
