---
name: command-repair-dotnet-cancellation
description: "Restore .NET cancellation through a broken asynchronous chain."
license: MIT
---

# Restore .NET cancellation through a broken asynchronous chain.

## Activation

Use when C# work ignores caller cancellation or leaks owned tasks. Exclude wrapping arbitrary synchronous work in Task.Run.

## Preparation

Prepare the task context with `./arexon command command-repair-dotnet-cancellation "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Trace the token from the public caller into each blocking or asynchronous dependency. Distinguish caller cancellation from the operation own timeout.

2. Pass tokens through supported boundaries and observe owned tasks. Dispose asynchronous resources at their real owner and avoid converting cancellation into a successful partial result.

3. Test cancellation before acquisition, during work and during disposal. Identify dependencies that cannot stop immediately and preserve any uncertain external effect rather than retrying it.

## Acceptance

- Cancellation reaches the qualified dependency chain and owned cleanup.
- Timeouts, failures and partial effects remain distinguishable.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
