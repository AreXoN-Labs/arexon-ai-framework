---
name: rule-javascript-integer-identity
description: "Preserve large integer identifiers across JavaScript number boundaries."
license: MIT
---

# Preserve large integer identifiers across JavaScript number boundaries.

## Activation

Apply when JSON or native inputs contain integer identity values. Exclude using floating tolerance to compare opaque identifiers.

## Execution

Check whether the supported numeric representation can preserve the required integer exactly. Keep opaque IDs as validated strings or another explicit supported representation when Number precision is insufficient. Do not silently round two distinct IDs into one key or mix incompatible BigInt serialization rules.

## Verification

Use adjacent integers beyond the exact Number range and verify they remain distinct or are rejected before identity-dependent behavior.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
