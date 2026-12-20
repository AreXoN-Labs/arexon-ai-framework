---
name: specialist-flutter-widget-lifecycle
description: "Keep Flutter widget state and subscriptions coherent. Use when Flutter widgets change controllers, subscriptions or asynchronous state updates."
license: MIT
---

# Keep Flutter widget state and subscriptions coherent

## Activation

Use when Flutter widgets change controllers, subscriptions or asynchronous state updates. Do not use for adding global state management without a demonstrated cross-widget ownership need.

## Procedure

1. Identify which object owns mutable state and which values are provided by the parent. Keep build methods declarative and avoid acquiring long-lived resources during repeated builds.

2. Initialize controllers and subscriptions in the appropriate state lifecycle method. When configuration changes, reconcile old and new dependencies in didUpdateWidget rather than continuing to observe the previous object.

3. Dispose owned resources and prevent late asynchronous results from updating a disposed or superseded state. A mounted check alone does not distinguish an old request from the current request on the same widget.

4. Exercise rebuild, key changes, replacement dependencies and removal using widget tests. Verify visible output and disposal behavior rather than relying only on an absence of setState-after-dispose diagnostics.

## Variant and failure path

A widget can remain mounted while its input identifies a different item. Associate asynchronous completion with the input that created it, and test two requests completing in the opposite order.

## Acceptance

- Controllers and subscriptions follow widget ownership through updates and disposal.
- Rebuild and stale-completion tests preserve the current item state without leaking the previous dependency.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
