---
name: rule-go-context-value-scope
description: "Keep Go context values request-scoped and narrowly typed."
license: MIT
---

# Keep Go context values request-scoped and narrowly typed.

## Activation

Apply when a Go call chain adds or reads context values. Exclude using context as a service locator or persistent domain store.

## Execution

Use a non-colliding key type and store only request information that legitimately crosses the call boundary. Pass required business dependencies explicitly. Do not let a missing contextual value silently select a more privileged or unrelated project default.

## Verification

Exercise missing and foreign-key cases through the consumer and confirm the request fails or uses its documented optional behavior without hidden global fallback.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
