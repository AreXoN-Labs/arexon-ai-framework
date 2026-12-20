---
name: rule-rust-feature-isolation
description: "Verify each Rust package declares the features it needs."
license: MIT
---

# Verify each Rust package declares the features it needs.

## Activation

Apply when Cargo feature or workspace dependency configuration changes. Exclude assuming all-features is a valid advertised combination.

## Execution

Inspect the affected package feature contract independently of workspace feature unification. Declare its own required features and preserve unsupported combinations explicitly; another member enabling a feature can conceal a broken standalone package. Do not broaden default features merely to repair that test.

## Verification

Build the targeted supported minimal combination when available and record any workspace-only configuration that the package cannot support independently.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
