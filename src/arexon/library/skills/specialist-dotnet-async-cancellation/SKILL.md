---
name: specialist-dotnet-async-cancellation
description: "Carry .NET cancellation through asynchronous work. Use when C# asynchronous operations use CancellationToken, Task or async disposal."
license: MIT
---

# Carry .NET cancellation through asynchronous work

## Activation

Use when C# asynchronous operations use CancellationToken, Task or async disposal. Do not use for wrapping synchronous computation in Task.Run without a responsiveness requirement.

## Procedure

1. Follow the token from the public operation into each cancellable dependency. Distinguish caller cancellation from an internally configured timeout and preserve that distinction in returned failures.

2. Avoid async void except at required event-handler boundaries with explicit error handling. Await owned tasks and dispose asynchronous resources at the scope that created them.

3. Inspect continuation context assumptions and shared mutable state. Do not add ConfigureAwait indiscriminately where UI code needs its dispatcher or library code already has an established policy.

4. Test cancellation before acquisition, during awaited work and during disposal. Observe task completion and returned values so a cancelled caller cannot receive a falsely successful partial result.

## Variant and failure path

A dependency that ignores CancellationToken can continue after the wrapper returns. Avoid automatic retries while its effect is uncertain and expose the actual dependency limitation instead of claiming enforced cancellation.

## Acceptance

- Owned tasks and async-disposable resources have observed completion paths.
- Tests distinguish cancellation, timeout, dependency failure and successful empty output without leaked background work.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
