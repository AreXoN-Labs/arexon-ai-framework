---
name: specialist-python-type-contracts
description: "Separate static Python types from runtime contracts. Use when Python annotations or typed interfaces change accepted values."
license: MIT
---

# Separate static Python types from runtime contracts

## Activation

Use when Python annotations or typed interfaces change accepted values. Do not use for adding runtime validation solely because an internal variable lacks annotations.

## Procedure

1. Locate the external value boundary and the supported Python/type-checker versions. Record which invariants are annotations only and which must be checked before invoking domain behavior.

2. Model alternatives with explicit unions and narrow them using observed discriminators. Avoid a broad cast that merely suppresses a checker where a malformed external value remains possible.

3. Check mutability and variance at protocol boundaries. A read-only sequence promise differs from a mutable list, and a protocol should expose only operations callers actually require.

4. Run the configured type checker when available and execute representative invalid values at the runtime boundary. Keep optional missing values distinct from valid false or zero values.

## Variant and failure path

When bool is an invalid integer value, an int annotation does not enforce that distinction. Define the runtime rule explicitly and test it without converting arbitrary objects through coercion.

## Acceptance

- Existing typed callers retain compatible signatures or receive an explicit migration.
- Runtime tests prove malformed external values cannot pass merely because annotations appear complete.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
