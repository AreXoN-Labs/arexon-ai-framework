---
name: command-quarantine-invalid-records
description: "Quarantine invalid records without hiding lost coverage."
license: MIT
---

# Quarantine invalid records without hiding lost coverage.

## Activation

Use when a dataset pipeline needs enforceable quality decisions. Exclude converting every malformed value into a default.

## Preparation

Prepare the task context with `./arexon command command-quarantine-invalid-records "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Define mandatory invariants and distinguish blocking defects from advisory warnings. Pin the data cut and rule versions before counting failures.

2. Apply the existing rule boundary with source identifiers and bounded diagnostics. Preserve invalid records in the approved quarantine scope rather than dropping them silently.

3. Exercise combined failures, unknown fields and a fully invalid batch. Reconcile accepted, quarantined and unresolved counts so downstream completeness cannot be overstated.

## Acceptance

- Every input disposition reconciles to the declared denominator.
- Invalid batches cannot produce an apparently complete accepted result.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
