---
name: specialist-rust-cargo-workspace
description: "Maintain coherent Cargo workspaces. Use when a Rust repository changes workspace membership, features or package boundaries."
license: MIT
---

# Maintain coherent Cargo workspaces

## Activation

Use when a Rust repository changes workspace membership, features or package boundaries. Do not use for upgrading toolchains or dependencies outside the requested compatibility change.

## Procedure

1. Inspect workspace members, resolver settings and package-specific manifests. Identify which features are additive and which combinations are intentionally unsupported rather than assuming all-features is always valid.

2. Place shared dependency constraints where the current workspace expects them. Check default features explicitly so moving a dependency does not silently enable a heavier or incompatible implementation.

3. Run the targeted member and feature combinations through existing commands. Check examples and development dependencies because workspace success can conceal a member that no longer builds independently.

4. Inspect public package contents and path dependencies if release packaging is in scope. Keep lockfile changes attributable to the intended manifest change and preserve the supported compiler policy.

## Variant and failure path

A feature unified by another workspace member may hide a missing direct feature declaration. Test the affected package separately where supported, including the minimal advertised feature combination.

## Acceptance

- Affected members build with their supported minimal and intended combined feature sets.
- Manifest and lockfile diffs do not introduce unexplained dependency or package-content changes.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
