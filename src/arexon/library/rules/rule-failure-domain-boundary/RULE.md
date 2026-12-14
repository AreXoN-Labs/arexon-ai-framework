---
name: rule-failure-domain-boundary
description: "Keep an optional subsystem failure inside its intended failure domain."
license: MIT
---

# Keep an optional subsystem failure inside its intended failure domain.

## Activation

Apply when one optional component can disable unrelated required work. Exclude ignoring failure of an actual shared safety prerequisite.

## Execution

Identify which result truly depends on the component. Preserve a clear unavailable or partial outcome for that dependent feature while allowing independent work to proceed. Do not silently substitute a weaker result or mark the whole product successful by hiding the optional failure.

## Verification

Fail the optional seam in an owned fixture and verify both dependent rejection and continued independent behavior.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
