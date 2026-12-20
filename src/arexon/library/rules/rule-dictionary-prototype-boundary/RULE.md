---
name: rule-dictionary-prototype-boundary
description: "Keep arbitrary data keys from becoming object behavior."
license: MIT
---

# Keep arbitrary data keys from becoming object behavior.

## Activation

Apply when external keys populate a JavaScript object dictionary. Exclude rewriting ordinary fixed-shape domain objects.

## Execution

Use an appropriate Map or prototype-free record where arbitrary names are valid data. Check own-key membership rather than inherited properties, and avoid unsafe merges that interpret special keys as object structure. Preserve the declared allowed-key contract independently of storage choice.

## Verification

Exercise inherited-looking and special keys as inert data and verify no unrelated prototype or lookup behavior changes.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
