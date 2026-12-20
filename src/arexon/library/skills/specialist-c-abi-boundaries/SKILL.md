---
name: specialist-c-abi-boundaries
description: "Stabilize C ABI ownership and layout. Use when C-compatible exported functions cross compiler, library or language boundaries."
license: MIT
---

# Stabilize C ABI ownership and layout

## Activation

Use when C-compatible exported functions cross compiler, library or language boundaries. Do not use for exposing C++ exceptions or language-specific object layouts as a stable ABI.

## Procedure

1. Write the ABI surface in terms of fixed ownership rules, explicit lengths and supported calling conventions. Distinguish opaque handles from structures whose layout consumers directly depend on.

2. Check integer widths, alignment and symbol visibility using the target toolchains already available. Keep exceptions and language runtime unwinding from crossing the C boundary.

3. Define allocation and release pairs at the same owning library boundary. Return errors through the documented channel and avoid a pointer whose lifetime depends on an undocumented temporary buffer.

4. Exercise a small foreign-shaped caller with empty, malformed and repeated release inputs where the API defines them. Verify binary exports independently of successful same-language linking.

## Variant and failure path

Extending a public struct can break a caller compiled with its old size. Use an established size/version field or a new opaque API when compatibility requires evolution, and test old-sized input explicitly.

## Acceptance

- Exported symbols, layouts and ownership pairs match the supported ABI contract.
- Boundary failures cannot unwind through foreign frames or return apparently valid handles to released storage.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
