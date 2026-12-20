---
name: command-repair-express-error-flow
description: "Repair an Express request that hangs or completes twice on failure."
license: MIT
---

# Repair an Express request that hangs or completes twice on failure.

## Activation

Use when middleware ordering or rejected asynchronous work breaks response completion. Exclude adding a framework-specific wrapper without checking supported behavior.

## Preparation

Prepare the task context with `./arexon command command-repair-express-error-flow "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Trace normal and error middleware order for the actual installed Express version. Identify which branch owns response completion and which transfers control onward.

2. Propagate asynchronous failures through the supported mechanism and avoid next after a terminal response. Preserve errors encountered after headers have already been sent.

3. Exercise synchronous failure, rejected work and partially written output through actual requests. Observe completion count and diagnostics rather than only invoking middleware functions in isolation.

## Acceptance

- Each request terminates once or deliberately continues through the pipeline.
- Asynchronous failure cannot hang the request or produce a second response write.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
