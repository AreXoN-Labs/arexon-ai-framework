---
name: specialist-react-component-contracts
description: "Design composable React component contracts. Use when React components change controlled inputs, event callbacks or reusable composition."
license: MIT
---

# Design composable React component contracts

## Activation

Use when React components change controlled inputs, event callbacks or reusable composition. Do not use for creating a design system for a one-off local view.

## Procedure

1. Identify whether each input is controlled, uncontrolled or intentionally initialized once. Define callback arguments and ownership so a parent can update state without reading component internals.

2. Keep interaction state and presentation props separate where that makes composition clearer. Preserve native element behavior and avoid ambiguous props whose combinations produce contradictory states.

3. Use composition or narrowly scoped render hooks for genuine variation. Avoid a large collection of mode booleans that creates untested combinations or hides which element owns focus and events.

4. Exercise controlled updates, keyboard interaction and disabled or loading states through the public component API. Verify callback count and event meaning, not only snapshot markup.

## Variant and failure path

Switching between controlled and uncontrolled modes mid-lifetime can discard user input. Either support that transition deliberately with tests or reject the unsupported contract clearly instead of accepting inconsistent ownership.

## Acceptance

- Public props and callbacks support the documented interaction without internal-state access.
- Boundary tests preserve user input, native behavior and a single clear owner for each mutable value.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
