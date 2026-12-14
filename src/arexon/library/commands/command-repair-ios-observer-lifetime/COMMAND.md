---
name: command-repair-ios-observer-lifetime
description: "Repair an iOS observer that survives the wrong screen lifetime."
license: MIT
---

# Repair an iOS observer that survives the wrong screen lifetime.

## Activation

Use when UIKit navigation duplicates listeners or updates a departed view. Exclude cancelling application-wide work solely because one screen is covered.

## Preparation

Prepare the task context with `./arexon command command-repair-ios-observer-lifetime "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Trace observer, delegate or timer ownership through creation, appearance, disappearance and final controller release. Distinguish temporary covering from permanent dismissal.

2. Pair registration with the intended owner lifetime and avoid retained-controller closure cycles. Guard late asynchronous results against the current screen context.

3. Exercise push/pop, modal dismissal and return to the same screen. Verify listener count and visible state rather than treating deallocation assumptions as execution proof.

## Acceptance

- Repeated navigation does not duplicate owned observers or requests.
- Late results cannot update a no-longer-current screen.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
