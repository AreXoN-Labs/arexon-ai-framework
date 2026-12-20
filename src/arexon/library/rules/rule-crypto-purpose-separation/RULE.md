---
name: rule-crypto-purpose-separation
description: "Use cryptographic material only for its declared protocol purpose."
license: MIT
---

# Use cryptographic material only for its declared protocol purpose.

## Activation

Apply when a change reuses keys, nonces or digests across cryptographic operations. Exclude inventing a new cryptographic protocol from general guidance.

## Execution

Follow the existing qualified protocol and library contract for key roles, randomness and nonce lifecycle. A digest, signature and encryption result serve different claims. Do not reinterpret a plain content hash as publisher authentication or reuse material merely because byte lengths match.

## Verification

Review exact protocol inputs and exercise supported official vectors where available; unavailable cryptographic verification remains unexecuted rather than simulated.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
