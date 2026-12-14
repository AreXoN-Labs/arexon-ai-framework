---
name: rule-rust-unsafe-invariant-ledger
description: "State the local invariant that makes each unsafe operation valid."
license: MIT
---

# State the local invariant that makes each unsafe operation valid.

## Activation

Apply when touched Rust code contains an unsafe block or unsafe trait. Exclude adding unsafe merely to remove an ownership diagnostic.

## Execution

Describe the concrete alignment, initialization, lifetime and aliasing facts required by the unsafe operation. Keep the unsafe region minimal and identify the safe boundary that establishes those facts; a comment repeating that code is safe is not an invariant.

## Verification

Check the boundary with valid and invalid construction paths using existing tools; distinguish sanitizer or interpreter checks from a proof of every unsafe execution.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
