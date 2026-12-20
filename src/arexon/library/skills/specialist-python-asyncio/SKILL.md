---
name: specialist-python-asyncio
description: "Make asyncio task lifetimes explicit. Use when Python coroutines create concurrent tasks, timeouts or asynchronous iterators."
license: MIT
---

# Make asyncio task lifetimes explicit

## Activation

Use when Python coroutines create concurrent tasks, timeouts or asynchronous iterators. Do not use for synchronous throughput tuning without asynchronous ownership.

## Procedure

1. Trace which coroutine owns every created task, including tasks spawned inside callbacks. Identify the point where the owner must observe success, cancellation or failure before returning.

2. Prefer structured task groups where their failure semantics fit. Check whether a sibling failure cancels useful work, and keep intentionally detached tasks under an explicit longer-lived owner.

3. Propagate cancellation after necessary cleanup. Bound cleanup work and avoid shielding a whole operation merely to hide cancellation; inspect whether timeout APIs cancel the underlying task.

4. Exercise cancellation before acquisition, during awaited work and during finalization. Observe remaining tasks after the operation rather than inferring cleanup from a returned exception.

## Variant and failure path

For an asynchronous generator, early consumer exit must release its owned resource. Use an explicit closing boundary when consumers may stop after one item; full exhaustion alone is an insufficient test.

## Acceptance

- A failing child cannot leave an unobserved background task or exception.
- Cancellation and timeout tests demonstrate cleanup and distinguish partial output from completed results.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
