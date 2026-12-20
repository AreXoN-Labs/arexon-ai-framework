---
name: command-diagnose-missing-values
description: "Diagnose missing analytical values without inventing observations."
license: MIT
---

# Diagnose missing analytical values without inventing observations.

## Activation

Use when missing fields or join gaps change an analytical result. Exclude imputing zero merely to obtain a complete table.

## Preparation

Prepare the task context with `./arexon command command-diagnose-missing-values "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the observation unit and distinguish absent records, missing fields, explicit nulls and legitimate zeros. Count missingness before transformation.

2. Trace source availability, collection and join mechanisms by relevant slices. Separate a known exclusion from an unknown observation that might alter the result.

3. Calculate supported summaries and sensitivity to justified handling choices. Preserve denominator changes and do not describe an imputed quantity as an actual measurement.

## Acceptance

- Missing-value categories and exclusions reconcile to source counts.
- Reported results retain uncertainty from unavailable observations.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
