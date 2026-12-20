---
name: specialist-model-integration
description: "Integrate a model interface without hardcoded model assumptions, hidden paid fallbacks or fabricated usage."
---

# Model integration

- Scope: The requested provider/client boundary and observed model capabilities; do not make an external model mandatory unless the product requires it.

1. Use explicit model identifiers and negotiated capability metadata instead of encoding a release list into core architecture. Distinguish catalog listing, account entitlement and a successful invocation.
2. Specify request, output, error and cancellation contracts. Reject unsupported modes explicitly; do not silently route to another paid endpoint or weaken required output validation.
3. Preserve authorization and data boundaries. Identify what leaves the project, which credentials the host supplies and what happens after an uncertain acknowledgement. Test malformed, truncated and retried responses with controlled fixtures before making live capability claims.
4. Capture actual available input/output/cache/reasoning counters with their aggregation semantics. Unknown native overhead and pricing remain unavailable rather than becoming zero or a hard budget guarantee.

Return the adapter, observed model/version/task scope and remaining limitations. A text-task success does not qualify every modality, tool interface or future model.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
