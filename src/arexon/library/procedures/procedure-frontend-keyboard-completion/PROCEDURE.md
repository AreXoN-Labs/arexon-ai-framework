---
name: procedure-frontend-keyboard-completion
description: "Complete a keyboard interaction through focus, state and recovery."
license: MIT
---

# Complete a keyboard interaction through focus, state and recovery.

## Activation

Use when a web control or composite widget cannot complete its task by keyboard. Exclude rebranding the interface or asserting screen-reader compliance from one key path. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Define the actual user goal and expected focus sequence in the existing component. Include the currently failing key, disabled state and the action that must remain reachable.

2. Prefer native controls and the established component contract. Repair event handling, focus ownership or semantics at the smallest boundary rather than layering conflicting keyboard listeners on every parent.

3. Exercise forward and reverse traversal, activation, escape or cancellation where relevant, and focus after a state update. Verify visible output and action count so a keyboard event cannot trigger duplicate effects.

4. Check the affected route with available browser tools and retain any unavailable assistive mode as untested. Preserve mouse and touch behavior through relevant regression without claiming all-platform accessibility from a local fixture.

## Acceptance

- The intended task completes with a coherent observable focus sequence.
- Repeated keys and state changes preserve one intended action and reachable controls.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
