---
name: specialist-rust-async-runtime
description: "Bound Rust asynchronous work and cancellation. Use when Rust futures, spawned tasks or runtime-bound I/O require lifecycle changes."
license: MIT
---

# Bound Rust asynchronous work and cancellation

## Activation

Use when Rust futures, spawned tasks or runtime-bound I/O require lifecycle changes. Do not use for choosing a runtime or adding executors without an existing asynchronous requirement.

## Procedure

1. Inspect which runtime drives the future and which values are held across await points. Determine whether Send bounds and runtime-specific I/O types are required by actual task movement.

2. Identify cancellation points and drop behavior. Keep partially updated shared state consistent when a future is dropped, and move non-cancellable completion work to an explicitly owned boundary.

3. Bound task spawning and channel capacity. Avoid blocking executor threads with synchronous work; use the existing bounded blocking facility only when its shutdown and resource behavior fit.

4. Exercise task failure, dropped receivers and cancellation while work is pending. Observe joined task results and shutdown completion rather than treating successful spawn as successful execution.

## Variant and failure path

A select branch can cancel another future after it has consumed part of an input. Inspect cancellation safety of the specific primitive and retain partial state when retrying would otherwise lose or duplicate data.

## Acceptance

- Pending work and channels have explicit bounds and every owned spawned task has an observed result.
- Cancellation tests preserve documented input-consumption semantics and release runtime-owned resources.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
