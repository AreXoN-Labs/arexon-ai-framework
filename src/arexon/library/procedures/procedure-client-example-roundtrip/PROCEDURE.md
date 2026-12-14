---
name: procedure-client-example-roundtrip
description: "Verify a documented client example against the actual parser and adapter."
license: MIT
---

# Verify a documented client example against the actual parser and adapter.

## Activation

Use when a request or CLI example must round-trip through a supported implementation. Exclude inventing flags or using a mock response as proof of live compatibility. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Extract the documented input, expected output and required environment from the accepted example. Keep placeholders distinguishable from real values and identify whether shell expansion is part of the interface.

2. Feed the example through the actual available parser or adapter using an owned fixture. Check emitted bytes and returned types rather than only comparing the example with a schema or help string.

3. Exercise one malformed or ambiguous variant that a reader could reasonably attempt. Preserve explicit false, empty, zero and omitted values where the public contract gives them different meanings.

4. Update only the example or implementation boundary that owns the mismatch and retain observed results. Separate local parser conformance, network behavior and deployed-client support, with unavailable scopes left unexecuted.

## Acceptance

- The example produces the stated observable result through the named interface.
- Likely reader errors have accurate diagnostics and no unintended effects.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
