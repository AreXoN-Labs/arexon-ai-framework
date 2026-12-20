---
name: command-repair-survey-answer-ranges
description: "Repair questionnaire ranges and routing before collecting responses."
license: MIT
---

# Repair questionnaire ranges and routing before collecting responses.

## Activation

Use when a survey has overlapping options or ambiguous missing-value states. Exclude treating a convenience survey as a clinical or population instrument.

## Preparation

Prepare the task context with `./arexon command command-repair-survey-answer-ranges "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify the intended construct, recall period and target respondent. Inspect every response category against the meaning needed for the planned analysis.

2. Make intervals mutually exclusive and provide legitimate unknown or not-applicable states. Keep refusal, missing response and actual zero separate in routing and required-field behavior.

3. Walk through boundary values and skip logic with representative interpretations. Produce a revised version and freeze analysis rules before distribution rather than claiming unobserved comprehension.

## Acceptance

- Boundary values map to one interpretable answer category.
- Routing and missingness support the declared bounded inference.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
