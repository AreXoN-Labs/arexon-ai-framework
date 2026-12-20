---
name: command-fix-react-stale-response
description: "Prevent an old React request from overwriting current state."
license: MIT
---

# Prevent an old React request from overwriting current state.

## Activation

Use when changing inputs can produce out-of-order asynchronous responses. Exclude using effects for a value derivable during render.

## Preparation

Prepare the task context with `./arexon command command-fix-react-stale-response "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Reproduce two requests completing in the opposite order from submission. Identify the effect owner and the input identity associated with each result.

2. Cancel supported work and guard result application against the current request identity. Keep effect dependencies truthful rather than suppressing a legitimate resynchronization.

3. Test unmount, rapid input changes and a dependency that completes despite abort. Verify current output and observer cleanup through the public component interaction.

## Acceptance

- Older completion cannot replace newer requested state.
- Remount and cancellation leave no duplicate subscription or stale update.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
