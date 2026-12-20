---
name: specialist-request-signing-replay
description: "Review signed-request scope, canonicalization and replay defenses using the existing protocol."
license: MIT
---

# Request Signing Replay

## Activation
- Use when a client/server protocol authenticates exact signed requests.
- Do not use for inventing a new cryptographic protocol or handling real signing keys in prompts.

## Procedure
1. Identify the existing signing specification, signer identity, audience and fields covered by the signature. Use admitted libraries or protocol tooling; do not design a custom algorithm merely to make a local example work.
2. Compare client and verifier canonicalization for method, target, headers and body. Exercise encoding, repeated headers and payload changes so different interpretations cannot share an accepted signature.
3. Test bounded timestamp/nonce or equivalent replay controls using synthetic keys and controlled time. Distinguish an identical retry permitted by an idempotency contract from unauthorized replay of a completed effect.
4. Verify key rotation, revoked identities and unavailable verification dependencies. A cryptographically valid signature is not authorization for every resource or action. Redact key material and record exact protocol versions and trust anchors; unsupported canonicalization or clock assumptions remain explicit gaps.

## Acceptance
- Mutated covered fields and out-of-scope audiences are rejected by both protocol ends.
- Replay and rotation fixtures preserve the declared idempotency and authorization boundary.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
