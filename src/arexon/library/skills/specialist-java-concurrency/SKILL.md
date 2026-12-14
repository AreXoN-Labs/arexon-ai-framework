---
name: specialist-java-concurrency
description: "Coordinate Java futures and shared state. Use when Java executors, futures or threads need bounded lifecycle and failure handling."
license: MIT
---

# Coordinate Java futures and shared state

## Activation

Use when Java executors, futures or threads need bounded lifecycle and failure handling. Do not use for introducing parallelism before identifying independent work or a latency constraint.

## Procedure

1. Identify executor ownership and which thread observes task results. Distinguish request-scoped work from a long-lived shared pool and keep shutdown responsibility with its creator.

2. Bound queued work and specify rejection behavior. Propagate interruption according to the API contract rather than swallowing InterruptedException and allowing cancelled work to continue silently.

3. Inspect synchronization around compound state changes and publication of mutable results. Prefer a clear confinement or lock boundary to a collection of individually thread-safe operations with a non-atomic invariant.

4. Exercise task failure, cancellation and shutdown while work is queued. Use deterministic coordination primitives to expose races and verify callers observe exceptional future completion.

## Variant and failure path

Cancelling a Future does not prove that native or blocking work has stopped. Record the operation-specific interruption behavior and avoid reissuing work whose external effect remains uncertain.

## Acceptance

- Owned executors terminate and rejected or failed tasks are visible to callers.
- Interruption tests preserve the documented partial-effect semantics and shared-state invariants.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
