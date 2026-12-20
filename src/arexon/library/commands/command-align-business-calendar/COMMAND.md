---
name: command-align-business-calendar
description: "Align business-period metrics without timezone boundary drift."
license: MIT
---

# Align business-period metrics without timezone boundary drift.

## Activation

Use when reports compare dates across time zones or business calendars. Exclude changing event timestamps to force matching totals.

## Preparation

Prepare the task context with `./arexon command command-align-business-calendar "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify event-time meaning, reporting zone and business-period rules. Pin daylight transitions, holidays or fiscal boundaries that affect membership.

2. Convert instants at the explicit boundary and derive calendar labels afterward. Preserve date-only values separately from instants instead of assigning arbitrary midnight offsets.

3. Check adjacent periods, repeated local hours and missing local times. Reconcile raw events to period totals and report any rules unavailable from the business calendar.

## Acceptance

- Events belong to the intended periods without double counting.
- Timezone and calendar assumptions are explicit and reproducible.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
