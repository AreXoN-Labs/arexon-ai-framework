---
name: specialist-web-animation-lifecycles
description: "Animate interfaces without corrupting interaction state. Use when web animations coordinate layout, component removal or repeated interaction."
license: MIT
---

# Animate interfaces without corrupting interaction state

## Activation

Use when web animations coordinate layout, component removal or repeated interaction. Do not use for adding motion when it does not serve the requested user interaction.

## Procedure

1. Identify the state transition the animation communicates and which element owns its completion. Keep the final application state independent from a callback that may never fire after cancellation.

2. Prefer properties and mechanisms supported by the existing UI stack. Inspect layout work and avoid animating large layout-dependent regions when a local transform or opacity change serves the same meaning.

3. Handle repeated activation, interruption and reduced-motion preference deliberately. Preserve focus and pointer behavior while elements enter or leave rather than leaving invisible interactive controls active.

4. Exercise rapid toggles, navigation during animation and the reduced-motion variant. Verify final state and cleanup in addition to the visual transition or timing curve.

## Variant and failure path

An element removed before transitionend cannot reliably signal completion. Use a lifecycle owner with an explicit cancellation or fallback path and ensure interrupted exits do not retain hidden overlays or scroll locks.

## Acceptance

- Interrupted and reduced-motion paths reach the same intended final interaction state.
- Animations leave no owned listener, overlay, focus trap or inaccessible hidden control after completion or cancellation.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
