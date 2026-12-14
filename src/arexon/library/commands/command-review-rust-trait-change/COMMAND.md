---
name: command-review-rust-trait-change
description: "Review a Rust trait change against downstream implementers."
license: MIT
---

# Review a Rust trait change against downstream implementers.

## Activation

Use when a public trait gains methods or stronger bounds. Exclude reviewing only an internal concrete method.

## Preparation

Prepare the task context with `./arexon command command-review-rust-trait-change "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the trait diff and identify supported static, generic and trait-object callers. Name the source-compatibility and behavioral promises being assessed.

2. Check object safety, associated types, blanket implementation conflicts and default-method behavior. Consider existing implementers rather than accepting a compile-successful local implementation as sufficient.

3. Compile representative downstream-shaped callers and exercise optional capability absence. Report source-only analysis separately when the supported consumer toolchain is unavailable.

## Acceptance

- Advertised dispatch forms and extension points remain usable.
- Any compatibility break has a concrete downstream example.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
