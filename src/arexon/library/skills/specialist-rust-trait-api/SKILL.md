---
name: specialist-rust-trait-api
description: "Design compatible Rust trait surfaces. Use when a Rust library introduces traits, blanket implementations or generic public bounds."
license: MIT
---

# Design compatible Rust trait surfaces

## Activation

Use when a Rust library introduces traits, blanket implementations or generic public bounds. Do not use for turning one concrete implementation into a speculative abstraction framework.

## Procedure

1. List the operations actual callers need and the ownership of receiver and results. Decide whether static dispatch, a trait object or an enum represents the supported extension points.

2. Check object safety, associated types and generic methods before committing to a trait-object API. Keep implementation details out of public bounds when they would constrain downstream users unnecessarily.

3. Inspect coherence and blanket implementations for conflicts with downstream implementations. Treat newly required trait methods and stronger bounds as potential compatibility changes, even when local callers still compile.

4. Compile representative owned, borrowed and trait-object callers using the repository test setup. Include the missing implementation or unsupported capability path without manufacturing default behavior that changes semantics.

## Variant and failure path

A default trait method can preserve source compatibility but still alter behavior. Exercise an existing implementer that relies on defaults, and document whether the new capability is optional or mandatory.

## Acceptance

- The intended dispatch forms compile and the documented extension points remain implementable.
- Downstream compatibility risks and default-method behavior are demonstrated with concrete caller examples.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
