---
name: rule-cleanup-after-assertion
description: "Register owned cleanup before assertions can abort a fixture."
license: MIT
---

# Register owned cleanup before assertions can abort a fixture.

## Activation

Apply when test setup acquires resources before later checks. Exclude closing resources borrowed from the test harness.

## Execution

Arrange cleanup immediately after successful acquisition using the existing fixture mechanism. A failing assertion must not skip teardown that lives later in the same function. Keep cleanup failures visible without replacing the original test evidence or recursively deleting unowned paths.

## Verification

Inject an assertion failure after acquisition and observe release plus preservation of unrelated sentinel state.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
