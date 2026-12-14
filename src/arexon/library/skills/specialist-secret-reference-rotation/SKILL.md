---
name: specialist-secret-reference-rotation
description: "Rotate scoped credential references without exposing values or assuming immediate revocation everywhere."
license: MIT
---

# Secret Reference Rotation

## Activation
- Use when an already authorized integration changes a credential or broker reference.
- Do not use for reading real secret values into prompts, arguments or evidence exports.

## Procedure
1. Identify the credential's issuer, audience, consumers and current reference without exposing the secret value. Distinguish revoking a local reference from invalidating the credential at an external issuer.
2. Plan the overlap and cutoff using the actual consumer behavior. Determine whether both versions can coexist and how cached sessions, workers or connection pools learn the new reference.
3. Exercise rotation with synthetic credentials or inert broker references first. Include an unavailable consumer, failed rollout and use of the revoked reference, while preserving the original working path until the declared transition permits removal.
4. Record successful consumers, unresolved caches and the evidence boundary with redacted identifiers where appropriate. Do not claim global revocation from a local configuration update or silently fall back to an old credential after cutoff. External credential actions require their existing explicit authority.

## Acceptance
- Synthetic consumers accept the new scoped reference and reject the revoked one under declared timing.
- The report separates local reference changes from externally observed credential revocation and unresolved consumers.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
