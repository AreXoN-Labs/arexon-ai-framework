---
name: command-plan-database-restore-drill
description: "Plan a restore drill against explicit data-loss and availability goals."
license: MIT
---

# Plan a restore drill against explicit data-loss and availability goals.

## Activation

Use when database recovery readiness needs more than an existing backup file. Exclude restoring over live data or declaring whole-service recovery from one query.

## Preparation

Prepare the task context with `./arexon command command-plan-database-restore-drill "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Define the intended recovery point, time boundary and required records. Pin the backup, runtime and configuration prerequisites the supported restore path actually needs.

2. Choose a fresh owned target and an approved observation plan. Include integrity, application access and data-cut checks with explicit missing external dependencies.

3. Execute only the permitted drill scope and compare observed recovery against the goals. Keep metadata restoration, service availability and external-effect reconciliation as separate outcomes.

## Acceptance

- The drill can prove its declared data and time objectives with observations.
- Unexecuted service dependencies cannot become a full recovery PASS.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
