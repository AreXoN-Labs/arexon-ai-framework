---
name: specialist-node-stream-backpressure
description: "Preserve Node stream backpressure and completion. Use when Node readable, writable or transform streams process incremental data."
license: MIT
---

# Preserve Node stream backpressure and completion

## Activation

Use when Node readable, writable or transform streams process incremental data. Do not use for loading a bounded small file where streaming adds no useful behavior.

## Procedure

1. Trace producer speed, writable capacity and stream ownership. Identify whether the current API uses stream.pipeline, async iteration or manual events and retain one coherent completion model.

2. Honor backpressure when writes return false or transform callbacks remain pending. Do not buffer arbitrary input in an array while claiming the operation remains streaming.

3. Propagate errors and cancellation across every stream stage, including source and sink cleanup. Distinguish emitted data from a successfully finalized destination.

4. Exercise a slow sink, malformed midstream input and an early consumer exit. Observe maximum queued work and the final close/error sequence, not merely the number of emitted chunks.

## Variant and failure path

A transform that acknowledges a chunk before asynchronous processing finishes can reorder data or hide late failures. Tie acknowledgment to completed processing or use a deliberately bounded concurrency mechanism.

## Acceptance

- Slow-consumer tests demonstrate bounded buffering and stable output ordering.
- Every interrupted or failed pipeline rejects completion and closes its owned stream stages.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
