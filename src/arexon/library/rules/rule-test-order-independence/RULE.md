---
name: rule-test-order-independence
description: "Keep test outcomes independent of earlier tests."
license: MIT
---

# Keep test outcomes independent of earlier tests.

## Activation

Apply when a test relies on shared module, cache or filesystem state. Exclude a documented multi-step scenario intentionally tested as one case.

## Execution

Establish each test starting state explicitly and reset only state the fixture owns. Do not repair order dependence by renaming tests or assuming the suite always runs alphabetically. Shared expensive immutable inputs may be reused without sharing mutable result state.

## Verification

Run the affected case alone and in a different relevant order when practical; a missing prior setup must fail as a test defect.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
