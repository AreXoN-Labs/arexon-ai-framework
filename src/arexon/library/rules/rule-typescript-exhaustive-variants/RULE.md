---
name: rule-typescript-exhaustive-variants
description: "Make TypeScript discriminated-union handling expose new variants."
license: MIT
---

# Make TypeScript discriminated-union handling expose new variants.

## Activation

Apply when a union drives behavior that differs by variant. Exclude switches over arbitrary open strings with intentional fallback.

## Execution

Keep the discriminator and payload narrowed together. Use the existing exhaustive-check pattern for closed unions instead of a default branch that silently treats a future variant as success. Validate external values before assuming they belong to the closed compile-time set.

## Verification

Add a temporary or fixture variant at the contract seam and confirm missing handling is detected; runtime unknown values retain explicit failure.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
