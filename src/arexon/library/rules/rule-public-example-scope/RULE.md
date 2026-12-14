---
name: rule-public-example-scope
description: "Keep public examples independent of private host configuration."
license: MIT
---

# Keep public examples independent of private host configuration.

## Activation

Apply when documentation moves from local notes into a public artifact. Exclude adding personal paths or infrastructure details for realism.

## Execution

Use project-relative paths and explicit neutral placeholders where the reader supplies host values. Do not copy private instructions, credentials or other-project configuration into examples. Preserve useful technical requirements without implying that one developer machine layout is a product dependency.

## Verification

Inspect the exact outgoing example for private paths and embedded configuration, including code blocks and generated metadata.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
