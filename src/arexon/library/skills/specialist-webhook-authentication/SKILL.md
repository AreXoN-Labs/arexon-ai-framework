---
name: specialist-webhook-authentication
description: "Validate incoming webhook origin, payload integrity and idempotent acknowledgement behavior."
license: MIT
---

# Webhook Authentication

## Activation
- Use when an application accepts signed or authenticated external webhook events.
- Do not use for a generic outgoing message connector or self-reported event identity.

## Procedure
1. Identify the provider's actual verification contract and the raw bytes or fields it covers. Preserve required canonical input before parsing or normalizing the payload; authentication must not depend on a caller-supplied trusted flag.
2. Verify audience, event type and endpoint scope using already admitted protocol mechanisms and synthetic secrets. Reject malformed or stale authentication with bounded diagnostics that do not echo keys or request bodies.
3. Bind event identity to the effect-processing record. Exercise duplicate delivery, changed payload under one identifier and a timeout after commit but before acknowledgement; a webhook sender's retry is not permission to duplicate an external effect.
4. Keep receipt acknowledgement, successful processing and downstream delivery as separate states. Test key rotation and unavailable verification dependencies. Record protocol/version evidence and explicitly retain unsupported cases instead of silently accepting unsigned fallback traffic.

## Acceptance
- Modified or unauthenticated fixture events cannot reach the protected effect handler.
- Duplicate and uncertain-acknowledgement cases preserve one logical effect with distinct receipt/processing status.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
