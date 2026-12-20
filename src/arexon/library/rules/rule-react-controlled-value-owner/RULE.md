---
name: rule-react-controlled-value-owner
description: "Keep a React input controlled by one declared value owner."
license: MIT
---

# Keep a React input controlled by one declared value owner.

## Activation

Apply when a component receives both value and change callbacks. Exclude a deliberately independent editing draft with explicit commit semantics.

## Execution

Preserve controlled versus uncontrolled ownership throughout the supported component lifetime. Do not initialize a local copy from every prop change or switch modes implicitly when a field becomes empty. Keep false, zero and empty string as valid values where the public contract allows them.

## Verification

Exercise parent updates and user edits around an empty value; no field may silently lose input or diverge from its declared owner.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
