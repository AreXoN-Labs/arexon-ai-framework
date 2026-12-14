---
name: command-diagnose-go-goroutine-leak
description: "Find the blocked ownership path in a Go goroutine leak."
license: MIT
---

# Find the blocked ownership path in a Go goroutine leak.

## Activation

Use when owned goroutines remain after request completion or cancellation. Exclude adding channels without a concurrency need.

## Preparation

Prepare the task context with `./arexon command command-diagnose-go-goroutine-leak "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Reproduce the leak with more pending work than the channel capacity. Identify which producer, consumer or worker is waiting and who owns channel closure.

2. Repair cancellation and completion coordination at that boundary. Keep senders from depending on an abandoned receiver and preserve one clear channel-closing owner.

3. Use deterministic coordination to test early consumer exit and worker failure. Observe goroutine completion and run the existing race-detector setup when available.

## Acceptance

- Pending producers and workers terminate after cancellation.
- Closure and failure tests avoid send-on-closed-channel behavior.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
