---
name: rule-diagram-claim-scope
description: "Keep architecture diagrams aligned with implemented boundaries."
license: MIT
---

# Keep architecture diagrams aligned with implemented boundaries.

## Activation

Apply when a diagram illustrates current product components or data flow. Exclude treating a clear diagram as proof that its depicted system works.

## Execution

Distinguish current paths from proposed extensions and show the actual owner of effects or stored state. Preserve important missing or external dependencies rather than drawing a complete pipeline because that is visually simpler. Do not hide a blocked qualification boundary behind an ordinary success arrow.

## Verification

Follow one real supported user path against source or observed evidence and identify any diagram edge that remains planned or unverified.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
