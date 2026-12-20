---
name: rule-java-equality-hash-stability
description: "Keep Java equality keys stable inside hashed collections."
license: MIT
---

# Keep Java equality keys stable inside hashed collections.

## Activation

Apply when equals or hashCode fields can change after insertion. Exclude changing identity semantics as stylistic cleanup.

## Execution

Choose immutable key fields or manage removal and reinsertion through the collection owner. Mutable equality fields can make an object unreachable in its old bucket. Preserve equals/hashCode consistency across supported subclasses and proxies rather than relying on one concrete implementation.

## Verification

Exercise insertion, relevant mutation and lookup through the actual collection seam; behavior must follow the declared identity contract.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
