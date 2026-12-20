---
name: rule-archive-duplicate-shadowing
description: "Reject ambiguous duplicate archive members before selecting payloads."
license: MIT
---

# Reject ambiguous duplicate archive members before selecting payloads.

## Activation

Apply when archive members can map to the same destination identity. Exclude assuming one familiar extractor resolves duplicates consistently.

## Execution

Normalize according to the existing extraction contract and detect duplicate names or equivalent target paths before publication. A listing may show a safe first member while extraction uses a later one. Preserve the archive input and reject ambiguity instead of choosing whichever member is easiest to read.

## Verification

Create a tiny owned archive with conflicting repeated members and verify the intake does not qualify one while publishing the other.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
