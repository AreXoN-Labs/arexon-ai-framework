---
name: rule-url-redirect-destination
description: "Recheck a server-side destination across redirects and resolution."
license: MIT
---

# Recheck a server-side destination across redirects and resolution.

## Activation

Apply when an approved service fetches caller-supplied URLs. Exclude performing network probes or broadening outbound access during review.

## Execution

Use the existing destination policy at the actual request boundary and inspect parsing, redirects, DNS and proxy behavior together. A permitted original hostname does not establish that a later destination is permitted. Preserve deny outcomes rather than retrying through another client or alias.

## Verification

Use an owned redirect/resolution fixture to test the concrete policy; source-only checks do not qualify real network isolation.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
