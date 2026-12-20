---
name: specialist-go-interface-design
description: "Keep Go interfaces small and substitutable. Use when Go packages need an interface around a concrete consumer boundary."
license: MIT
---

# Keep Go interfaces small and substitutable

## Activation

Use when Go packages need an interface around a concrete consumer boundary. Do not use for introducing interfaces for every struct or only to mirror an implementation.

## Procedure

1. Start with the consuming function and list the methods it actually calls. Define the interface near that consumer unless an existing shared contract already owns it.

2. Inspect value versus pointer method sets and nil behavior. An interface containing a typed nil pointer is not a nil interface; preserve caller-visible absence semantics explicitly.

3. Keep ownership and error behavior part of the method contract. Avoid returning broad interfaces when callers need a concrete result or when a single function parameter would be sufficient.

4. Exercise a real implementation and a minimal test implementation through the consumer. Include a missing dependency or nil-backed implementation case where the public API permits construction.

## Variant and failure path

A later method addition can break every downstream implementer. Prefer a separate optional interface or a narrower consumer when only some implementations provide the new capability.

## Acceptance

- A minimal consumer implementation satisfies the interface without irrelevant methods.
- Nil, error and optional-capability behavior are observable and do not rely on accidental concrete-type checks.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
