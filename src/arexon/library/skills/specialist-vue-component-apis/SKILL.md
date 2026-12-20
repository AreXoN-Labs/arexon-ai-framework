---
name: specialist-vue-component-apis
description: "Keep Vue component props and events coherent. Use when Vue components expose props, emitted events or v-model bindings."
license: MIT
---

# Keep Vue component props and events coherent

## Activation

Use when Vue components expose props, emitted events or v-model bindings. Do not use for building a generic component abstraction without a reusable interaction requirement.

## Procedure

1. List the inputs the parent owns and the events by which a child requests change. Keep prop mutation out of the child unless the established contract explicitly shares a mutable object.

2. Define v-model names and payload shapes according to the project supported Vue version. Preserve the difference between an omitted prop, an empty value and an internal default.

3. Check slot scope and attribute forwarding when extracting components. Ensure listeners and native attributes land on the intended element rather than disappearing into an unexpected wrapper.

4. Exercise parent-driven updates, child events and multiple model bindings through a small consumer component. Verify payload meaning and event count rather than relying solely on type declarations.

## Variant and failure path

A local draft may intentionally differ from a prop during editing. Define commit, cancel and parent-refresh behavior explicitly so a watcher cannot silently overwrite unsaved user input.

## Acceptance

- Public props, slots and emitted events support the intended parent-child ownership.
- Draft, default and forwarding tests preserve user interaction without hidden mutation of parent state.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
