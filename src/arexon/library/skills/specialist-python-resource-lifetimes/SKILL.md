---
name: specialist-python-resource-lifetimes
description: "Repair Python resource ownership. Use when Python code opens files, iterators, generators or context-managed resources."
license: MIT
---

# Repair Python resource ownership

## Activation

Use when Python code opens files, iterators, generators or context-managed resources. Do not use for redesigning unrelated application ownership or installing resource monitors.

## Procedure

1. Draw acquisition, transfer and release paths for each resource. Determine whether the function owns the resource or merely borrows it; never close a caller-owned handle by assumption.

2. Place cleanup around the operation that can fail after acquisition. Use context managers or an exit stack when conditional resources must unwind in reverse acquisition order.

3. Test an exception after each meaningful acquisition and an early generator close. Do not rely on reference counting or garbage collection timing to satisfy observable lifetime guarantees.

4. Keep the primary error distinguishable from cleanup failure. If cleanup itself can fail, preserve enough diagnostic information to report incomplete finalization without claiming the operation completed normally.

## Variant and failure path

A generator acquires resources when iteration begins, not necessarily when created. Verify both a never-started generator and a started generator abandoned after one yield; their ownership states differ.

## Acceptance

- Owned handles close on success, failure and early iteration termination.
- Borrowed handles remain usable, and cleanup failures are observable rather than converted into a successful result.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
