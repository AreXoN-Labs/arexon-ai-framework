---
name: template-provider-adapter-contract
description: "Record a provider adapter's real capabilities and unsupported surfaces."
license: MIT
---

# Record a provider adapter's real capabilities and unsupported surfaces.

## Activation

Use when a model-provider seam needs compatibility or intake evidence. Exclude hardcoding one model generation or requiring a paid external model. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- provider: {observed_identity, available_models, model_source, protocol_revision}.
- surfaces: {request_shape, reply_schema, cancellation, streaming, errors, native_usage_fields}.
- evidence: {fixture_checks, real_calls_if_authorized, unsupported_capabilities, token_scope, artifact_digest}.

1. Treat model discovery as observed metadata and keep optional features explicit. Distinguish structured reply parsing from actual transport acceptance, and preserve partial output when a request fails.

2. Attach registered fixture observations separately from native provider results. Record cumulative or subset counter semantics before aggregation; absent usage fields stay unknown rather than being estimated and relabeled native. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- Supported requests and failures have a concrete adapter contract.
- Real-provider execution and fixture-only checks cannot be conflated.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
