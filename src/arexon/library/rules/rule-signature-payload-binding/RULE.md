---
name: rule-signature-payload-binding
description: "Verify the exact payload and identity required by the signature protocol."
license: MIT
---

# Verify the exact payload and identity required by the signature protocol.

## Activation

Apply when signed content is parsed or normalized before verification. Exclude assuming a valid signature authenticates any displayed derivative.

## Execution

Keep raw signed bytes, algorithm policy and expected signer scope tied to the artifact. Use the existing verified parser/serializer rules when canonicalization is part of the protocol. A signature over one object does not automatically attest a modified projection or authorize its execution.

## Verification

Alter one bound field in an owned vector and confirm verification fails; separate signer authentication from a matching content digest.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
