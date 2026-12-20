---
name: specialist-android-compose-state
description: "Keep Compose state stable across recomposition. Use when Android Compose screens change state hoisting, remembered values or keyed effects."
license: MIT
---

# Keep Compose state stable across recomposition

## Activation

Use when Android Compose screens change state hoisting, remembered values or keyed effects. Do not use for migrating a view-based application without a requested Compose feature.

## Procedure

1. Identify the state owner and the lifecycle across recomposition and navigation. Separate remember, saveable UI state and durable model state according to the actual restoration requirement.

2. Hoist editable state to the consumer boundary that needs control. Avoid retaining derived values with missing keys or mutating state during composition in a way that causes repeated recomposition.

3. Key effects and list items by stable domain identity. Tie coroutine work to the intended composition or model lifetime rather than launching unobserved work from rendering code.

4. Exercise item reorder, parameter changes, screen removal and supported state restoration. Check user-visible draft and selection behavior, not only the number of recompositions.

## Variant and failure path

Remembered state without the right key can follow an array position after items move. Use the domain item identity and test a reorder with distinct edited values so a misplaced state cannot pass unnoticed.

## Acceptance

- Recomposition and reordering preserve state only for the intended identity.
- Effects cancel or survive according to their declared owner, and restoration claims match actual tests.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
