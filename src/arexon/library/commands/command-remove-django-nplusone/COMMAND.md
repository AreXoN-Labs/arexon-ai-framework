---
name: command-remove-django-nplusone
description: "Remove a Django per-record query pattern without losing response data."
license: MIT
---

# Remove a Django per-record query pattern without losing response data.

## Activation

Use when a view or serializer issues queries that grow with result count. Exclude database-wide tuning without an observed application query issue.

## Preparation

Prepare the task context with `./arexon command command-remove-django-nplusone "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Capture a representative request with several related records and locate when querysets are evaluated. Inspect template and serializer field access, including deferred fields.

2. Choose appropriate single-valued or multi-valued eager loading for the observed access. Preserve ordering, annotations, distinct behavior and pagination semantics.

3. Compare response content and query growth on empty and populated cases. A lower query count is insufficient if related data disappeared or the new prefetch loads an unbounded table.

## Acceptance

- Required response content remains unchanged under the targeted query budget.
- The tested per-record query-growth mechanism is eliminated rather than hidden.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
