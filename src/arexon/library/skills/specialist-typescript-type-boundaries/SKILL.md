---
name: specialist-typescript-type-boundaries
description: "Narrow TypeScript values at external boundaries. Use when TypeScript consumes unknown JSON, events or dynamically typed package inputs."
license: MIT
---

# Narrow TypeScript values at external boundaries

## Activation

Use when TypeScript consumes unknown JSON, events or dynamically typed package inputs. Do not use for adding runtime schemas to trusted internal values without a boundary requirement.

## Procedure

1. Keep external values unknown until the required shape is observed. Identify which fields discriminate supported variants and which optional fields genuinely represent missing information.

2. Use explicit guards or the existing runtime validator before narrowing. A type assertion does not inspect a value, and broad any propagation can invalidate guarantees in otherwise typed callers.

3. Model readonly and mutable views according to ownership. Preserve exact optional-property semantics where configured and avoid treating absent, undefined and null as interchangeable without an API rule.

4. Run the configured compiler and execute malformed, extra-field and wrong-variant inputs at the public seam. Check behavior after JavaScript consumers bypass TypeScript declarations entirely.

## Variant and failure path

A generic function can promise more than it validates. Test at least two structurally different instantiations and ensure the return type reflects observed information rather than an unchecked caller-provided type parameter.

## Acceptance

- Unsupported external variants fail before domain callbacks or mutations occur.
- Compiler checks and runtime tests establish different guarantees and are reported separately.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
