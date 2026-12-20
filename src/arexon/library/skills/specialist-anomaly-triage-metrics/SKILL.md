---
name: specialist-anomaly-triage-metrics
description: "Triage a metric anomaly by separating instrumentation, population and actual behavior changes."
license: MIT
---

# Anomaly Triage Metrics

## Activation
- Use when a monitored metric deviates from an established analytical baseline.
- Do not use for declaring an automatic causal explanation from one unusual point.

## Procedure
1. Confirm the metric definition, observation cutoff and completeness of the current period. Check pipeline freshness, duplicate ingestion and changed event schemas before attributing the deviation to user or system behavior.
2. Compare the anomaly across the relevant source, geography, version or cohort slices. Preserve denominators and units; a composition shift can change an aggregate even when each group's behavior remains stable.
3. Inspect baseline seasonality and uncertainty at the available sample size. Use a comparable historical window and identify whether thresholds were defined before the event; repeated exploratory slicing should not be presented as a prespecified significance test.
4. Rank plausible causes by observations they predict, and run the smallest discriminating check. Record the verified source defect or unresolved behavioral hypothesis with its scope. If data is incomplete, mark the alert inconclusive rather than backfilling an invented normal value.

## Acceptance
- The triage distinguishes a synthetic ingestion defect from a population-composition change.
- Conclusions retain metric versions, data completeness and unresolved causal alternatives.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
