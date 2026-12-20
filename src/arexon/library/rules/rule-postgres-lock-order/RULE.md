---
name: rule-postgres-lock-order
description: "Keep PostgreSQL lock acquisition order consistent across competing operations."
license: MIT
---

# Keep PostgreSQL lock acquisition order consistent across competing operations.

## Activation

Apply when transactions acquire overlapping row or object locks. Exclude serializing every transaction without a demonstrated conflict.

## Execution

Trace actual wait edges and the order in which the involved operations reach their locks. Use a coherent order or smaller supported transaction boundary that preserves the invariant. A retry policy may handle victims but does not remove a recurrent cycle by itself.

## Verification

Reproduce the relevant interleaving with owned data where permitted and verify both successful effect and bounded loser behavior.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
