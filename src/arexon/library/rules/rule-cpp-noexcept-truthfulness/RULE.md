---
name: rule-cpp-noexcept-truthfulness
description: "Keep noexcept consistent with every reachable operation."
license: MIT
---

# Keep noexcept consistent with every reachable operation.

## Activation

Apply when a C++ function gains noexcept or moves through generic containers. Exclude declaring noexcept as a cosmetic performance hint.

## Execution

Inspect allocation, callbacks and member operations that can throw before strengthening the guarantee. Unexpected throws from a noexcept boundary can terminate the process; choose the contract intentionally and retain the established error channel for recoverable failures.

## Verification

Inject a supported failure path through the existing test seam and verify recoverable errors do not become unexpected termination.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
