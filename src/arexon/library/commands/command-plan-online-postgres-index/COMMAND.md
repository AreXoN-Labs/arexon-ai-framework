---
name: command-plan-online-postgres-index
description: "Plan a PostgreSQL index change around live writers and cleanup."
license: MIT
---

# Plan a PostgreSQL index change around live writers and cleanup.

## Activation

Use when an approved PostgreSQL workload needs an online index change. Exclude executing a production schema mutation from a planning template.

## Preparation

Prepare the task context with `./arexon command command-plan-online-postgres-index "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the table, query need, existing indexes and supported PostgreSQL behavior. Inspect write activity and long transactions relevant to the change.

2. Plan the supported online build with observable validity and failure states. Include resource cost and invalid-index cleanup rather than treating statement return alone as usable completion.

3. Exercise an owned test case if available and define the live verification and rollback conditions. Preserve unexecuted production actions and any required operational authorization.

## Acceptance

- The plan includes validity checks, live-writer assumptions and failure cleanup.
- Test evidence is not promoted to an observed production change.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
