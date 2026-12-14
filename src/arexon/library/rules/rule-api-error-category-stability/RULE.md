---
name: rule-api-error-category-stability
description: "Keep API recovery categories stable when diagnostic wording changes."
license: MIT
---

# Keep API recovery categories stable when diagnostic wording changes.

## Activation

Apply when an error adapter or public failure shape is edited. Exclude exposing private exception internals for caller recovery.

## Execution

Choose machine-readable categories from the actual client decision contract. Preserve conflict, invalid input and unavailable distinctions through serialization, including partial-effect metadata where needed. A clearer human message cannot compensate for a status/category pair that tells clients to perform the wrong recovery.

## Verification

Exercise representative failures through the public adapter and verify clients can choose the documented next action without parsing prose.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
