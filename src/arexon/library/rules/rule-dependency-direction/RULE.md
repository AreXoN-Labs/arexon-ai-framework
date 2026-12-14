---
name: rule-dependency-direction
description: "Keep dependencies pointing toward the declared stable contract."
license: MIT
---

# Keep dependencies pointing toward the declared stable contract.

## Activation

Apply when a change introduces cross-layer imports or callbacks. Exclude enforcing a new architecture across unrelated working modules.

## Execution

Locate the existing boundary and identify which side owns the interface. Avoid a lower-level module importing a concrete higher-level host merely to obtain configuration or logging. Introduce a narrow caller-supplied dependency only when it removes the actual cycle without duplicating domain policy.

## Verification

Inspect the affected import graph and exercise a minimal consumer without booting the higher-level application.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
