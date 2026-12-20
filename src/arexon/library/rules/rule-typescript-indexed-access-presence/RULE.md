---
name: rule-typescript-indexed-access-presence
description: "Check indexed-value presence where the key is not guaranteed."
license: MIT
---

# Check indexed-value presence where the key is not guaranteed.

## Activation

Apply when a dynamic key indexes an array or dictionary. Exclude adding checks to statically proven tuple positions.

## Execution

Model the possibility that an index returns no value, even if a broad type assertion says otherwise. Distinguish an absent key from a stored undefined where the contract cares. Use an existing presence API rather than a truthiness test that rejects valid false or zero.

## Verification

Exercise missing, zero, false and present values through the consumer, preserving each documented interpretation.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
