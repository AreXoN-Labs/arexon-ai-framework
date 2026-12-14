---
name: rule-python-mutable-default-isolation
description: "Keep per-call mutable defaults independent."
license: MIT
---

# Keep per-call mutable defaults independent.

## Activation

Apply when a Python function or data model supplies mutable defaults. Exclude an intentionally shared cache with an explicit owner.

## Execution

Create fresh mutable defaults at the per-call or per-instance boundary. Inspect nested containers as well as the outer object; copying one list can still retain shared mutable members. Preserve deliberately shared state only when that ownership is part of the interface.

## Verification

Invoke two independent consumers, mutate the first result and confirm the second remains unchanged unless sharing is explicitly promised.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
