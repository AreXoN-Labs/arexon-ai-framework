---
name: command-verify-pagination-traversal
description: "Verify complete API traversal under the promised pagination model."
license: MIT
---

# Verify complete API traversal under the promised pagination model.

## Activation

Use when cursor pagination may duplicate or omit required records. Exclude assuming every live list is a fixed snapshot.

## Preparation

Prepare the task context with `./arexon command command-verify-pagination-traversal "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Define ordering, tie-breakers, filters and whether traversal observes a snapshot or live updates. Record expected end-of-list signals separately from empty intermediate pages.

2. Traverse equal-key fixtures and mutate records between pages under the supported consistency model. Reuse a cursor with incompatible filters to test drift rejection.

3. Accumulate identifiers independently and compare completeness against the promised scope. Report unsupported snapshot guarantees instead of weakening the observed traversal test.

## Acceptance

- Ordering and cursor scope remain stable under supported changes.
- Duplicates, omissions and incomplete traversal remain measurable outcomes.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
