---
name: rule-react-list-domain-identity
description: "Key stateful React rows by stable domain identity."
license: MIT
---

# Key stateful React rows by stable domain identity.

## Activation

Apply when items with editable state can reorder or be inserted. Exclude static presentation with no identity-sensitive state.

## Execution

Choose a key that identifies the underlying item rather than its current index or a random value generated while rendering. Preserve intentional state reset only when the domain identity really changes. Reusing an index can move one item draft or focus into another.

## Verification

Edit two distinct rows, reorder them and verify each value and intended focus remain attached to its own item.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
