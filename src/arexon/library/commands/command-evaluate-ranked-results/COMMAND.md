---
name: command-evaluate-ranked-results
description: "Evaluate ranked results at the query and candidate-set boundary."
license: MIT
---

# Evaluate ranked results at the query and candidate-set boundary.

## Activation

Use when a ranking system needs relevance and coverage assessment. Exclude scoring only returned winners without considering missing candidates.

## Preparation

Prepare the task context with `./arexon command command-evaluate-ranked-results "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin queries, candidate sets and independent relevance judgments. Define how unjudged candidates, ties and multiple relevant items affect the intended task.

2. Compute the chosen query-level metrics and inspect missing required candidates. Keep aggregate averages separate from failed queries and coverage limitations.

3. Check an empty result, a relevant item below the cutoff and a misleading high-ranked item. Report label uncertainty and avoid tuning the ranker on hidden evaluation answers.

## Acceptance

- Metrics reflect the declared query and candidate scope.
- Missing relevance labels and failed queries cannot disappear into the mean.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
