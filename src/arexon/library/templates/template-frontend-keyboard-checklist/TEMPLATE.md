---
name: template-frontend-keyboard-checklist
description: "Record keyboard task evidence for one interface control."
license: MIT
---

# Record keyboard task evidence for one interface control.

## Activation

Use when a component needs keyboard interaction verification. Exclude claiming universal accessibility from checked labels or one screenshot. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- task: {control, initial_state, intended_action, browser_conditions}.
- sequence: [{key, expected_focus, expected_state, actual_observation}].
- boundaries: {reverse_traversal, cancellation, disabled_state, dynamic_update, untested_assistive_modes}.

1. Choose a meaningful complete task rather than a list of unrelated key presses. Include the failure that prompted the check and preserve focus visibility and reachable content throughout the sequence.

2. Record actual browser execution separately from source reasoning or mocked component events. Check action count and final state so a control does not appear keyboard-accessible while triggering duplicate mutations. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The sequence reaches the intended action with coherent focus.
- Untested assistive modes and platform variants remain explicit.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
