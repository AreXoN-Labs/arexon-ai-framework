---
name: command-validate-temporal-predictions
description: "Validate predictions using only information available at decision time."
license: MIT
---

# Validate predictions using only information available at decision time.

## Activation

Use when a forward-looking model uses historical features or rolling windows. Exclude random splitting that ignores the prediction horizon.

## Preparation

Prepare the task context with `./arexon command command-validate-temporal-predictions "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Define prediction time, target horizon and source availability timestamps. Distinguish an event occurring earlier from its data becoming available to the model.

2. Build supported temporal folds with appropriate gap and overlap rules. Fit preprocessing within each training boundary and preserve delayed labels and revised observations.

3. Exercise a future-information counterexample and compare fold outcomes under the declared protocol. Report unavailable history rather than substituting a convenient random split.

## Acceptance

- Features and preprocessing respect decision-time availability.
- Temporal overlap and delayed labels cannot silently inflate evaluation.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
