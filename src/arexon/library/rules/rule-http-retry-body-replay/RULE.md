---
name: rule-http-retry-body-replay
description: "Check request-body replayability before retrying or redirecting."
license: MIT
---

# Check request-body replayability before retrying or redirecting.

## Activation

Apply when a client resends a streamed or non-seekable request body. Exclude assuming transport retry preserves application idempotency.

## Execution

Determine whether the source can supply identical bytes again under its actual ownership contract. Do not resend a partly consumed stream after a redirect or challenge and report it as the original request. Preserve operation identity and uncertain server effects separately from body replay capability.

## Verification

Use a non-seekable owned body and a controlled redirect/retry seam; reject unsupported replay rather than sending a truncated second request.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
