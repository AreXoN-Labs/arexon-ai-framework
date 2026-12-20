---
name: specialist-node-event-loop
description: "Remove Node event-loop stalls responsibly. Use when a Node request or interactive process exhibits measured event-loop blocking."
license: MIT
---

# Remove Node event-loop stalls responsibly

## Activation

Use when a Node request or interactive process exhibits measured event-loop blocking. Do not use for rewriting asynchronous code merely because a loop or synchronous API appears.

## Procedure

1. Reproduce the latency symptom and locate synchronous work on the event-loop path. Separate CPU cost, blocking filesystem calls and excessive callback scheduling using available project measurements.

2. Reduce unnecessary work or partition it at an existing operation boundary before adding workers. Keep input order and cancellation semantics explicit when yielding between batches.

3. Use worker threads only for a workload that benefits from isolated computation. Account for message copying, startup, ownership and bounded outstanding requests rather than moving the bottleneck blindly.

4. Measure the same representative input before and after the change. Include responsiveness of another pending operation and verify that error handling still reaches the original caller.

## Variant and failure path

A chain of microtasks can starve timers and I/O even though each callback is short. Use an appropriate scheduling boundary for fairness and check user-visible latency rather than treating await as automatic yielding.

## Acceptance

- Measurements show which operation stopped blocking and include the unchanged workload definition.
- Concurrency or batching changes preserve ordering, cancellation and bounded pending work.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
