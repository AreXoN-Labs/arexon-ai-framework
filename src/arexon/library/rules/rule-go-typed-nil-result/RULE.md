---
name: rule-go-typed-nil-result
description: "Keep typed-nil Go interface results distinct from absence."
license: MIT
---

# Keep typed-nil Go interface results distinct from absence.

## Activation

Apply when a Go interface can contain a nil pointer result. Exclude adding reflection to every interface call.

## Execution

Check the concrete result before returning it as an interface when nil means absence. An interface with a dynamic type can remain non-nil even when its contained pointer is nil; do not make callers discover that through an unexpected method panic.

## Verification

Exercise the absent concrete result through the real interface-returning function and verify the documented absence or error behavior.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
