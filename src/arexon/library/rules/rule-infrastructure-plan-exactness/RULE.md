---
name: rule-infrastructure-plan-exactness
description: "Bind infrastructure review to the exact plan that may execute."
license: MIT
---

# Bind infrastructure review to the exact plan that may execute.

## Activation

Apply when an infrastructure plan is regenerated after review. Exclude executing apply from a readable planning artifact.

## Execution

Keep resource replacement, access and state changes attached to one exact plan identity. Reconcile changed bytes and computed unknowns before treating prior approval as applicable. Preserve the decision owner scope and do not infer that the declared configuration is always the intended live truth.

## Verification

Compare the reviewed and proposed plan identities and retain unresolved replacements or unknown consequences for the existing decision path.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
