---
name: command-explain-postgres-deadlock
description: "Explain a PostgreSQL deadlock through transaction wait edges."
license: MIT
---

# Explain a PostgreSQL deadlock through transaction wait edges.

## Activation

Use when a reported deadlock has a bounded transaction evidence trail. Exclude retrying indefinitely without identifying the lock-order conflict.

## Preparation

Prepare the task context with `./arexon command command-explain-postgres-deadlock "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Collect the permitted deadlock report and transaction operations with stable identities. Separate the victim transaction from the operation that created each wait edge.

2. Draw the cycle and locate the inconsistent acquisition order or widened transaction scope. Propose the smallest ordering or batching correction that preserves the business invariant.

3. Reproduce the interleaving with owned data where permitted and test victim retry semantics. Keep uncertain external effects outside automatic database retry claims.

## Acceptance

- The diagnosis accounts for every edge in the observed cycle.
- The tested correction preserves the invariant and bounded retry behavior.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
