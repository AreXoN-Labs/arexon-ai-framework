---
name: command-classify-infrastructure-drift
description: "Classify infrastructure drift before choosing a reconciliation action."
license: MIT
---

# Classify infrastructure drift before choosing a reconciliation action.

## Activation

Use when observed infrastructure differs from its declared configuration. Exclude automatically overwriting live changes to restore textual similarity.

## Preparation

Prepare the task context with `./arexon command command-classify-infrastructure-drift "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the observed and declared versions and identify resource ownership. Distinguish intentional emergency changes, stale state and unauthorized or unexplained differences.

2. Trace user impact and dependencies for each material difference. Compare adopting, reverting or investigating the drift without assuming the declaration always represents current intent.

3. Prepare an ownership-aware action proposal with current evidence and rollback limits. Do not execute changes or recreate unknown resources from a historical state record alone.

## Acceptance

- Every material drift item has evidence, ownership and proposed disposition.
- Unknown live effects remain unresolved until independently observed.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
