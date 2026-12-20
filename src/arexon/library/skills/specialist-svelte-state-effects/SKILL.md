---
name: specialist-svelte-state-effects
description: "Separate Svelte derivation from lifecycle effects. Use when Svelte state, derived values or reactive effects change behavior."
license: MIT
---

# Separate Svelte derivation from lifecycle effects

## Activation

Use when Svelte state, derived values or reactive effects change behavior. Do not use for rewriting components to another reactivity mode without a compatibility requirement.

## Procedure

1. Confirm the project Svelte version and component reactivity mode. Identify stored values, derived values and effects using that supported model rather than mixing incompatible idioms.

2. Keep pure derivation in the appropriate derived mechanism. Limit effects to external synchronization and avoid effect-driven state updates that create circular or order-dependent computations.

3. Trace effect cleanup and asynchronous work across dependency changes. Preserve component ownership when callbacks continue after a new input or component destruction.

4. Exercise input changes, repeated mounting and list identity through the compiled component. Check final visible behavior and cleanup rather than assuming source-level reactive syntax proves correct scheduling.

## Variant and failure path

A value captured before an asynchronous boundary may no longer correspond to current component input. Associate completion with the request that created it, and reject or ignore stale results according to the existing UI contract.

## Acceptance

- Derived values update without effect feedback loops or redundant stored copies.
- Lifecycle tests release owned work and prevent old asynchronous output from replacing current state.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
