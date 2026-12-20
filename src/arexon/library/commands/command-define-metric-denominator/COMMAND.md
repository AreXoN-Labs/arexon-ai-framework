---
name: command-define-metric-denominator
description: "Define a metric denominator that survives implementation changes."
license: MIT
---

# Define a metric denominator that survives implementation changes.

## Activation

Use when teams report different values for a supposedly shared metric. Exclude choosing a dashboard formula without a population definition.

## Preparation

Prepare the task context with `./arexon command command-define-metric-denominator "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Name the decision, observation unit, eligible population and reporting window. Separate numerator events from denominator entities and define repeated-event handling.

2. Write inclusion, exclusion, time-zone and missing-value rules with examples. Trace joins and filters that can multiply rows or remove eligible entities.

3. Compute boundary fixtures independently and pin the resulting contract. Record historical comparability limits before replacing an older metric under the same label.

## Acceptance

- Independent calculations agree on eligibility and denominator membership.
- Version changes cannot silently redefine a historical metric.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
