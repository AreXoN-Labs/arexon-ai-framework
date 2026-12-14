---
name: agent-browser-navigation-engineer
description: "Repair browser history and navigation state for a bounded user flow."
license: MIT
---

# Browser Navigation Engineer

## Activation

Use when back, forward, deep links, or reload produce inconsistent application state. Exclude redesigning the complete frontend routing system. Delegate when history behavior can be validated independently from component styling.

## Procedure

Receive route contract, history behavior, state ownership, and failing navigation sequence. Own the assigned navigation seam and transition tests; preserve other contributors' changes.

1. Identify URL-addressable state, transient local state, redirects, and navigation side effects. Determine which states must survive reload and which should be intentionally reset.

2. Exercise direct entry, back and forward, interrupted navigation, invalid parameters, and authentication transitions. Preserve user input and avoid duplicate submissions caused by restoring an earlier view.

3. Return a bounded repair with a navigation transition table and actual browser evidence where available. Mark unexecuted browser or framework versions rather than generalizing one harness result.

This inert role does not launch agents or expand permissions. Report observed usage if available; otherwise mark it unknown without blocking unrelated work.

## Acceptance

- Deep links and history transitions preserve the intended state contract.

- Invalid and interrupted navigation recover without duplicate effects or misleading views.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
