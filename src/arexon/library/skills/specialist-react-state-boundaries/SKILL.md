---
name: specialist-react-state-boundaries
description: "Place React state at the correct owner. Use when React components coordinate editable state, derived values or shared selections."
license: MIT
---

# Place React state at the correct owner

## Activation

Use when React components coordinate editable state, derived values or shared selections. Do not use for adding a global store without a state-sharing or lifetime requirement.

## Procedure

1. Identify the source of truth for each value and the events that change it. Separate server observations, editable drafts and values that can be derived during render without separate state.

2. Place state at the narrowest owner that spans its consumers. Use stable keys when identity should survive updates and change a key deliberately when a subtree must reset.

3. Update related values coherently using the project existing reducer or state pattern. Avoid copying props into state unless the component explicitly owns an independent draft with a reset contract.

4. Exercise edits, parent updates, removal and reordering through user-visible interactions. Check that the selected item and draft stay attached to the correct identity instead of merely checking rendered array length.

## Variant and failure path

A stale closure can read an older value when updates are queued. Use the supported functional update form or an explicit reducer where the next value depends on previous state, and test rapid repeated interaction.

## Acceptance

- Derived and stored values cannot drift under repeated interactions or parent refresh.
- Identity and reset tests preserve the intended item state without an unnecessary global owner.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
