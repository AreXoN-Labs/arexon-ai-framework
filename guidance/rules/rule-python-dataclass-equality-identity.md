---
name: rule-python-dataclass-equality-identity
description: "Choose dataclass equality and hashing from actual identity."
license: MIT
---

# Choose dataclass equality and hashing from actual identity.

## Activation

Apply when dataclass objects become keys or equality-bearing domain records. Exclude adding hashability solely to silence a container error.

## Execution

Identify which fields define stable identity before enabling generated equality or hashing. Mutable state and caches should not silently change a key comparison; frozen outer records do not make nested objects immutable. Use an explicit immutable key when the object itself evolves.

## Verification

Check equal and unequal records plus a post-construction mutation; dictionary membership and domain identity must follow the documented contract.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
