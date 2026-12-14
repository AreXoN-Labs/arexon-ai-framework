---
name: command-trace-field-lineage
description: "Trace a derived field back to exact input versions."
license: MIT
---

# Trace a derived field back to exact input versions.

## Activation

Use when an analytical output cannot be explained from its transformations. Exclude claiming full lineage from matching column names.

## Preparation

Prepare the task context with `./arexon command command-trace-field-lineage "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Choose the disputed output field and pin its dataset version. Follow joins, filters, aggregations and renames back to actual source identities.

2. Record each transformation and grain change with its parameters. Distinguish an observed edge from an inferred or unavailable upstream step.

3. Recompute a small representative output where permitted and compare the traced value. Preserve manual steps and inaccessible sources as unresolved lineage gaps.

## Acceptance

- The selected value has a traceable transformation path.
- Missing edges cannot be mistaken for verified source provenance.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
