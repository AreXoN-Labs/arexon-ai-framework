---
name: rule-rust-iterator-sizehint-trust
description: "Treat iterator size hints as allocation hints rather than completion proof."
license: MIT
---

# Treat iterator size hints as allocation hints rather than completion proof.

## Activation

Apply when Rust code preallocates or validates from size_hint. Exclude using an exact-size contract already established by a trusted type.

## Execution

Respect the iterator contract when interpreting lower and upper hints. Avoid unsafe writes or a completeness claim based on an estimate that an arbitrary iterator does not guarantee. Bound allocation independently and let actual iteration determine the observed element set.

## Verification

Use an iterator whose bounds differ from its remaining output and verify the consumer neither loses elements nor writes beyond initialized storage.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
