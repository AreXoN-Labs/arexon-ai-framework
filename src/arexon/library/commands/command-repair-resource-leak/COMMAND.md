---
name: command-repair-resource-leak
description: "Repair a Python resource leak on incomplete consumption."
license: MIT
---

# Repair a Python resource leak on incomplete consumption.

## Activation

Use when an owned file or iterator remains open after early exit. Exclude closing resources borrowed from callers.

## Preparation

Prepare the task context with `./arexon command command-repair-resource-leak "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Trace acquisition, ownership transfer and cleanup for the smallest leaking example. Include a consumer that stops after the first result rather than exhausting the iterator.

2. Place finalization at the actual owner boundary using existing context-manager facilities. Keep the primary operation error observable if cleanup also fails.

3. Test success, early close, input failure and failed cleanup. Verify borrowed resources remain usable and no partially consumed result is relabeled complete.

## Acceptance

- Owned resources close across all tested termination paths.
- Borrowed handles and failure diagnostics remain preserved.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
