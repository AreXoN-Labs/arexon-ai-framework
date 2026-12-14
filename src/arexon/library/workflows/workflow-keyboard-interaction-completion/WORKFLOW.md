---
name: workflow-keyboard-interaction-completion
description: "Complete a non-form keyboard task across focus and component state."
license: MIT
---

# Complete a non-form keyboard task across focus and component state.

## Activation

Use when a menu, dialog, list or composite control has a concrete keyboard failure. Exclude claiming all assistive-technology support from a source or screenshot check. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Capture the task and currently failing key sequence in the existing UI. Identify the element owning focus, mutable state and the actual action before adding event handlers.

2. Define forward and reverse traversal, activation and cancellation where applicable. Prefer native behavior and existing component conventions, preserving a coherent focus sequence through disabled items and dynamic content.

3. Implement assigned semantic or event changes and exercise repeated input. Check visible state, action count and cancellation so a keyboard sequence cannot trigger duplicate effects or leave unreachable controls.

4. Request independent interaction review with realistic content in available browser tools. Return the working route and original failure sequence, with mouse or touch regression and untested assistive modes explicitly separated from observed keyboard use.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- The task completes with coherent visible focus and action count.
- State changes preserve reachable controls and explicit scope limits.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
