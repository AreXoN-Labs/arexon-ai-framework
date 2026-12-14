---
name: command-calibrate-probabilities
description: "Check whether predicted probabilities match observed frequencies."
license: MIT
---

# Check whether predicted probabilities match observed frequencies.

## Activation

Use when model probabilities inform thresholds or downstream decisions. Exclude equating classification accuracy with calibrated confidence.

## Preparation

Prepare the task context with `./arexon command command-calibrate-probabilities "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the evaluated population, predictions and observed labels. Identify whether the calibration question concerns the whole population or a decision-relevant slice.

2. Compare predicted probability to observed frequency using a justified grouping or scoring method. Inspect sample support and avoid declaring small bins reliable from a smooth chart.

3. Test any calibration transform on data separate from its fit set. Report uncertainty, slice limits and discrimination changes without assuming a better calibration score improves every decision.

## Acceptance

- Calibration claims trace to supported prediction/label observations.
- Fit leakage and low-support slices remain visible.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
