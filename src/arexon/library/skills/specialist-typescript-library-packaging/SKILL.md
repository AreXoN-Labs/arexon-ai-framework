---
name: specialist-typescript-library-packaging
description: "Publish coherent TypeScript library surfaces. Use when a TypeScript package changes exports, declarations or ESM/CommonJS builds."
license: MIT
---

# Publish coherent TypeScript library surfaces

## Activation

Use when a TypeScript package changes exports, declarations or ESM/CommonJS builds. Do not use for publishing packages or switching package managers without authorization.

## Procedure

1. Inspect package exports, type declarations and supported module consumers. Define whether the package supports ESM, CommonJS or both before changing build outputs.

2. Align emitted file extensions, declaration locations and conditional export branches. Avoid a source-only path that works through the repository compiler but is absent from the packed distribution.

3. Check dependency versus peer-dependency ownership and duplicate runtime copies. Keep development-only types from leaking into public declarations unless downstream consumers can resolve them.

4. Inspect an approved local package archive and exercise representative consumer imports outside the source tree. Separate successful type resolution from successful runtime loading in each advertised module mode.

## Variant and failure path

Conditional exports may select different implementations for import and require. Verify both type and runtime branches where both are supported; a single bundler test can hide an incompatible branch.

## Acceptance

- Every advertised export resolves to shipped code and matching declarations.
- Consumer checks expose missing files or undeclared dependencies without relying on workspace path aliases.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
