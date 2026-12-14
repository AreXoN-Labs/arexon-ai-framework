---
name: specialist-go-concurrency
description: "Coordinate bounded Go goroutines and channels. Use when Go workers share channels, queues or mutable state."
license: MIT
---

# Coordinate bounded Go goroutines and channels

## Activation

Use when Go workers share channels, queues or mutable state. Do not use for introducing goroutines into short sequential work without a concurrency need.

## Procedure

1. Define who creates, sends to and closes every channel. Separate producer completion from consumer cancellation so no receiver closes a channel still used by a sender.

2. Bound workers and outstanding jobs according to the operation contract. Include backpressure in submission rather than creating one goroutine per unbounded input item.

3. Preserve ownership of mutable values sent through channels. Copy or synchronize shared backing arrays and maps where a sender can otherwise mutate data while a receiver reads it.

4. Exercise early consumer exit, producer failure and worker panic handling according to project policy. Use the existing race-detector setup when available and observe all owned goroutine exits.

## Variant and failure path

A buffered channel can postpone a leak rather than eliminate it. Test more jobs than its capacity, cancel the consumer and verify producers can terminate without a receiver draining the remaining queue.

## Acceptance

- Channel closure has one owner and cancellation cannot produce a send-on-closed-channel path.
- Bounded overload and early-exit tests finish without leaked goroutines or corrupted shared values.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
