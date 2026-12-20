---
name: rule-rust-poisoned-lock-policy
description: "Handle a poisoned Rust lock as an invariant question."
license: MIT
---

# Handle a poisoned Rust lock as an invariant question.

## Activation

Apply when shared Rust state may be accessed after a panic under a lock. Exclude mechanically unwrapping every lock or discarding all state.

## Execution

Determine whether the protected invariant can be trusted after interruption. Recover the inner state only under an explicit validation or repair policy; otherwise return a meaningful failure. Do not equate lock acquisition success with the domain data being consistent.

## Verification

Inject a controlled panic in an owned fixture and check the next caller follows the declared reject or validated-recovery policy.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
