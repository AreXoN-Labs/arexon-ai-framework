---
name: command-challenge-causal-claim
description: "Challenge a causal statement without overclaiming what the data identifies."
license: MIT
---

# Challenge a causal statement without overclaiming what the data identifies.

## Activation

Use when a report attributes an outcome to one factor. Exclude medical recommendations or causal-effect estimation from insufficient evidence.

## Preparation

Prepare the task context with `./arexon command command-challenge-causal-claim "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Extract the population, exposure, outcome and temporal claim. Separate prediction, participant explanation and observed association from causation.

2. Draw plausible confounding, reverse-causation and selection paths. Inspect how the available design addresses alternatives rather than treating adjustment or a mechanism story as automatic identification.

3. Recommend evidence-proportional wording and the design needed to strengthen it. Require current primary and expert support for consequential health or policy interpretation.

## Acceptance

- The review identifies actual assumptions and alternative causal paths.
- Claim wording does not exceed the design evidence.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
