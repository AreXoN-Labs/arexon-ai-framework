---
name: specialist-swiftui-state
description: "Keep SwiftUI view identity and state ownership aligned. Use when SwiftUI views change bindings, observable state or collection identity."
license: MIT
---

# Keep SwiftUI view identity and state ownership aligned

## Activation

Use when SwiftUI views change bindings, observable state or collection identity. Do not use for replacing the application architecture without a concrete state-lifecycle problem.

## Procedure

1. Identify the owner of each mutable value and the observation mechanism supported by the target toolchain. Distinguish state retained by view identity from transient values recomputed when a view description is rebuilt.

2. Pass bindings only when a child is allowed to edit the owner state. Keep derived presentation values derived and avoid duplicating a model field into local state without explicit draft semantics.

3. Use stable collection identifiers and deliberate task identities. A changed identity can reset state or cancel view-owned work, so connect those effects to the domain item rather than its current array position.

4. Exercise parent updates, item reordering and view disappearance through the available UI test seam. Check saved drafts and pending work ownership instead of assuming repeated rendering means state recreation.

## Variant and failure path

A modal editing draft may need commit and cancel behavior independent of model refresh. Define that boundary explicitly and test a parent refresh while the draft is open before changing observation wrappers.

## Acceptance

- State remains attached to the intended identity across supported view updates.
- Bindings, draft transitions and view-owned asynchronous work follow a single observable ownership contract.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
