---
name: rule-http-conditional-update-version
description: "Bind conditional updates to the representation version actually checked."
license: MIT
---

# Bind conditional updates to the representation version actually checked.

## Activation

Apply when HTTP clients update a resource concurrently. Exclude treating an ETag as a permission or a universal byte-integrity proof.

## Execution

Preserve the supported precondition validator through the effect boundary instead of checking a version and then unconditionally writing later. Distinguish stale-precondition failure from missing resources and malformed requests. Follow the protocol strong/weak comparison rule for the operation being performed.

## Verification

Coordinate two updates from one observed version and verify the stale contender cannot silently overwrite the accepted newer representation.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
