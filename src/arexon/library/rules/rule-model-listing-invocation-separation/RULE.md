---
name: rule-model-listing-invocation-separation
description: "Keep model catalog availability separate from successful invocation."
license: MIT
---

# Keep model catalog availability separate from successful invocation.

## Activation

Apply when a client lists or selects current or future model IDs. Exclude hard-coding one generation or reasoning-effort whitelist.

## Execution

Preserve provider-issued IDs and supported reasoning metadata without inferring an actual completed model call. Default to the current host model when the task does not request another. Reject explicitly unavailable capabilities and keep unknown support unknown rather than inventing a fallback request.

## Verification

Check a future-shaped catalog ID and an unavailable selection through the existing metadata seam; do not label listing-only evidence as invocation qualification.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
