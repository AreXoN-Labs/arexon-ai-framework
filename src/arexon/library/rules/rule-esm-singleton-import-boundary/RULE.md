---
name: rule-esm-singleton-import-boundary
description: "Avoid accidental duplicate singleton state across module entry points."
license: MIT
---

# Avoid accidental duplicate singleton state across module entry points.

## Activation

Apply when one dependency is loaded through different ESM or CommonJS paths. Exclude assuming every pair of import paths creates duplicate modules.

## Execution

Inspect the actual export map and resolved runtime module identities. Choose the supported shared entry point when class identity or caches must be shared; do not rely on source aliases to prove two consumer branches use the same initialized instance.

## Verification

Load representative supported consumers and compare the required shared identity or behavior, including initialization failure.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
