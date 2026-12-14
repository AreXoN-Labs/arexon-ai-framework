---
name: specialist-react-effect-lifetimes
description: "Synchronize React effects without stale work. Use when React effects connect subscriptions, asynchronous requests or imperative resources."
license: MIT
---

# Synchronize React effects without stale work

## Activation

Use when React effects connect subscriptions, asynchronous requests or imperative resources. Do not use for using an effect to compute a value that belongs directly in rendering.

## Procedure

1. Identify the external system each effect synchronizes with and the inputs that change that synchronization. Remove effects whose only purpose is deriving one render value from another.

2. Keep dependency lists truthful and stabilize ownership rather than suppressing warnings. Avoid moving a changing value into a ref solely to hide a legitimate resynchronization requirement.

3. Pair setup and cleanup so repeated development mounting and dependency changes remain valid. For asynchronous requests, cancel supported work or ignore stale completion using an explicit request identity.

4. Exercise unmount, rapid input changes and a late response from an older request. Observe subscriptions and visible output so stale work cannot overwrite the currently requested result.

## Variant and failure path

An abort request does not guarantee a dependency cannot complete anyway. Guard result application against the current request identity when correctness depends on ordering, and test the late-completion case explicitly.

## Acceptance

- Every owned effect resource has matching cleanup across remount and input change.
- Older asynchronous completion cannot overwrite newer state, and dependency correctness does not rely on disabled checks.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
