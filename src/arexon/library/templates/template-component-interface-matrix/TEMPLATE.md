---
name: template-component-interface-matrix
description: "Record component input ownership and event semantics."
license: MIT
---

# Record component input ownership and event semantics.

## Activation

Use when a reusable UI component changes props, slots or callbacks. Exclude building an entire design system for one local presentation change. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- component: {name, supported_stack, consumers, purpose}.
- inputs: [{name, owner, omitted_meaning, valid_values, lifetime}].
- events: [{name, payload, effect_owner, repeated_action_policy}].
- cases: {controlled_update, local_draft, disabled_state, parent_refresh, consumer_example}.

1. Resolve each mutable value's source of truth before adding mode flags. Distinguish an independent draft from a copied prop and specify commit, cancel and refresh behavior where editing requires it.

2. Exercise one real consumer shape and conflicting input combinations through available tools. Keep unsupported controlled/uncontrolled transitions explicit instead of relying on implementation defaults to choose ownership silently. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- Consumers can determine who owns each mutable value and effect.
- Callbacks and input combinations have observable meaning and failure behavior.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
