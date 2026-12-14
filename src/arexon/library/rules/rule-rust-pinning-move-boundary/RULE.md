---
name: rule-rust-pinning-move-boundary
description: "Preserve pinning guarantees at ownership and projection boundaries."
license: MIT
---

# Preserve pinning guarantees at ownership and projection boundaries.

## Activation

Apply when Rust code pins a self-referential or otherwise move-sensitive value. Exclude introducing Pin for an ordinary movable object.

## Execution

Identify exactly which value must remain at a stable address and which fields can be projected safely. Do not assume pinning a pointer makes every pointee invariant true, or that a mutable reference permits moving a pinned value. Prefer existing safe projection facilities.

## Verification

Exercise the supported construction, use and drop path; source-review any unsafe projection and report unavailable specialized checks without installing tools.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
