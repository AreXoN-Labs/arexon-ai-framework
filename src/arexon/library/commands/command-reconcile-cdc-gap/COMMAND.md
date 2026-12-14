---
name: command-reconcile-cdc-gap
description: "Locate a missing change between CDC and a destination snapshot."
license: MIT
---

# Locate a missing change between CDC and a destination snapshot.

## Activation

Use when change events disagree with the materialized destination. Exclude using event counts alone as proof of reconciliation.

## Preparation

Prepare the task context with `./arexon command command-reconcile-cdc-gap "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Choose comparable source and destination cuts with stable keys and change positions. Separate transaction commit order from event arrival order.

2. Trace inserts, updates and tombstones through the missing interval. Account for duplicates and lag before labeling a source change permanently lost.

3. Compare keyed state and prepare a bounded repair or escalation. Preserve uncertain positions and do not replay arbitrary events into live storage without existing authorization.

## Acceptance

- Discrepancies identify exact keys and comparable observation cuts.
- Lag, replay duplicates and genuinely missing changes remain distinguishable.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
