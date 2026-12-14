---
name: specialist-node-module-interop
description: "Resolve Node ESM and CommonJS boundaries. Use when Node packages fail across module types, export maps or dynamic imports."
license: MIT
---

# Resolve Node ESM and CommonJS boundaries

## Activation

Use when Node packages fail across module types, export maps or dynamic imports. Do not use for converting an entire repository to one module system without a scoped requirement.

## Procedure

1. Inspect package type fields, file extensions, export conditions and the actual Node versions supported. Trace the failing import to the package boundary instead of changing unrelated syntax.

2. Choose a supported interop path for that boundary, preserving asynchronous initialization when dynamic import is required. Do not assume transpiler behavior matches the runtime loader.

3. Check default and named exports using the package actual runtime shape. Keep path resolution independent of repository-only aliases and distinguish filesystem paths from module specifiers.

4. Exercise the failing consumer and the opposite advertised module mode. Include initialization errors and a missing export so loading cannot appear successful while returning an incomplete namespace.

## Variant and failure path

A dependency may expose distinct import and require entry points with separate singleton state. Avoid loading both inadvertently when shared caches or class identity must remain consistent across the process.

## Acceptance

- Supported consumers load the intended exported values under the actual runtime loader.
- No unsupported deep import or duplicate initialization is introduced to conceal an export-map mismatch.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
