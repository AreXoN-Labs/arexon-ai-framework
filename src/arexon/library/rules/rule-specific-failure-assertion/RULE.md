---
name: rule-specific-failure-assertion
description: "Assert the failure distinction the caller actually depends on."
license: MIT
---

# Assert the failure distinction the caller actually depends on.

## Activation

Apply when a negative test accepts any exception. Exclude tests of a deliberately unspecified fatal boundary.

## Execution

Choose the documented error category and verify the protected outcome, not only that something failed. A setup error or unrelated TypeError must not satisfy a test intended to prove denied permission or a specific domain rejection. Preserve useful diagnostic differences.

## Verification

Temporarily use the plausible wrong failure in an owned fixture and confirm the test rejects it rather than remaining green.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
