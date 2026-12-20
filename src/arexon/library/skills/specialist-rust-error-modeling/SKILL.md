---
name: specialist-rust-error-modeling
description: "Preserve actionable Rust error information. Use when Rust fallible APIs need error enums, conversion or propagation changes."
license: MIT
---

# Preserve actionable Rust error information

## Activation

Use when Rust fallible APIs need error enums, conversion or propagation changes. Do not use for wrapping every error in strings without a caller decision requirement.

## Procedure

1. Identify decisions callers must make after failure, such as retrying, correcting input or stopping. Model those distinctions as stable variants rather than matching display text.

2. Keep source errors when diagnostic context matters, but avoid exposing internal dependency types unintentionally in public interfaces. Decide whether errors cross thread or ownership boundaries.

3. Place conversions at subsystem boundaries and preserve the failing operation context. Avoid mapping cancellation, invalid input and unavailable resources into one apparently recoverable failure.

4. Test each public variant through the real fallible seam and exercise propagation through a caller. Check that logging or formatting does not become the only place where essential error data exists.

## Variant and failure path

Partial work may survive an error. Include completion or effect information where callers need it, and do not imply that Result::Err automatically rolls back external mutations performed before returning.

## Acceptance

- Callers can distinguish required recovery choices without parsing error strings.
- Source context survives propagation and partial-effect cases cannot be mislabeled as fully reverted failures.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
