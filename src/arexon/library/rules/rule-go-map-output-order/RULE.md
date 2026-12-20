---
name: rule-go-map-output-order
description: "Sort Go map-derived output when order is part of the contract."
license: MIT
---

# Sort Go map-derived output when order is part of the contract.

## Activation

Apply when a Go map contributes to serialized or compared ordered output. Exclude sorting maps whose caller explicitly treats order as irrelevant.

## Execution

Choose a stable ordering from domain keys before producing ordered output. Avoid relying on one observed map traversal or sorting by incidental pointer/string formatting. Keep value equivalence separate from byte-identical representation where consumers require canonical output.

## Verification

Create equivalent maps with different insertion paths and compare the promised output ordering without hard-coding the implementation traversal.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
