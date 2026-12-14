---
name: command-bound-queue-backpressure
description: "Bound queued work without losing ownership or acknowledgments."
license: MIT
---

# Bound queued work without losing ownership or acknowledgments.

## Activation

Use when producers outrun consumers or cancellation abandons pending work. Exclude increasing queue size to hide an unbounded workload.

## Preparation

Prepare the task context with `./arexon command command-bound-queue-backpressure "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify the producer, queue and worker ownership model with arrival and service constraints. Define when an item is accepted, completed or still pending.

2. Apply the existing bounded capacity and backpressure policy. Keep rejection, cancellation and retry semantics explicit so queue admission is not confused with successful processing.

3. Exercise saturation, worker failure and early consumer shutdown. Reconcile accepted, completed, rejected and uncertain items without blindly acknowledging or replaying effects.

## Acceptance

- Pending work remains bounded under the tested overload.
- Every accepted item has an observable completion or unresolved ownership state.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
