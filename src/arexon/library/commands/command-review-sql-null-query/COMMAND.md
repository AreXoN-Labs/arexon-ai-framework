---
name: command-review-sql-null-query
description: "Review SQL results for NULL and outer-join meaning errors."
license: MIT
---

# Review SQL results for NULL and outer-join meaning errors.

## Activation

Use when a query loses or miscounts rows around NULL values. Exclude normalizing all missing values into an arbitrary default.

## Preparation

Prepare the task context with `./arexon command command-review-sql-null-query "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Define the expected population and distinguish absent joined rows from present rows with NULL fields. State aggregate denominator rules before editing the query.

2. Inspect predicates across join and filter boundaries, including NOT IN and nullable comparisons. Preserve the intended unmatched rows rather than moving conditions mechanically.

3. Run a small fixture containing unmatched, NULL, zero and duplicate-key cases. Reconcile detailed rows to aggregates and compare with an independently stated expectation.

## Acceptance

- The query retains the intended unmatched and missing-value semantics.
- Aggregate denominators reconcile without hidden row multiplication or exclusion.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
