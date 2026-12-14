---
name: rule-go-defer-loop-release
description: "Do not postpone per-item resource release until a long Go loop returns."
license: MIT
---

# Do not postpone per-item resource release until a long Go loop returns.

## Activation

Apply when a Go loop acquires resources and defers cleanup in its outer function. Exclude defers belonging to one short bounded lifetime.

## Execution

Scope each acquired resource to the operation that consumes it when it should be released per iteration. A defer runs at function return, so accumulating deferred closes can exhaust descriptors despite every close appearing in source. Preserve errors from required completion separately.

## Verification

Use a bounded resource counter across several iterations and check peak outstanding ownership, including an early operation failure.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
