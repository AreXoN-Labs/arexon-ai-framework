---
name: rule-python-finally-return-suppression
description: "Do not suppress Python failures by returning from finally."
license: MIT
---

# Do not suppress Python failures by returning from finally.

## Activation

Apply when a finally block can return or redirect control flow. Exclude normal cleanup without control-flow replacement.

## Execution

Keep cleanup separate from the operation result. A return or competing exception in finally can replace an active failure; preserve the primary failure and expose cleanup failure according to the existing interface rather than manufacturing a normal result.

## Verification

Raise a controlled error inside the protected operation and check that outer callers still observe its required category after finalization.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
