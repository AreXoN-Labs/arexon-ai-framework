---
name: rule-clock-control-seam
description: "Control time at the operation boundary instead of sleeping for luck."
license: MIT
---

# Control time at the operation boundary instead of sleeping for luck.

## Activation

Apply when timeouts, scheduling or expiration affect a test. Exclude replacing a real platform timing qualification with fake-clock success.

## Execution

Supply the existing explicit clock seam for deterministic boundary checks. Separate elapsed monotonic time from wall-clock identity and avoid tests that depend on a scheduler waking within an arbitrary sleep. Keep at least the relevant real-time integration evidence separately scoped.

## Verification

Exercise just-before, exact-boundary and just-after values, then report any actual clock or scheduling path not executed.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
