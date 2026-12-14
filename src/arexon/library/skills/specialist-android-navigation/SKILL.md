---
name: specialist-android-navigation
description: "Preserve Android navigation and argument identity. Use when Android apps change navigation graphs, back stacks or deep-link handling."
license: MIT
---

# Preserve Android navigation and argument identity

## Activation

Use when Android apps change navigation graphs, back stacks or deep-link handling. Do not use for replacing the navigation framework without a concrete route behavior requirement.

## Procedure

1. Define each destination identity and the arguments required to construct its state. Keep large mutable objects out of navigation arguments when a stable identifier and existing state owner are sufficient.

2. Inspect back-stack operations and launch modes before changing route handling. Decide whether repeated navigation creates a new instance, returns to an existing one or updates its arguments.

3. Handle deep links and restored routes through the same argument-validation boundary. Preserve missing or unsupported destination behavior rather than silently opening a misleading default screen.

4. Exercise direct deep link, internal navigation, back action and recreation using supported tools. Compare visible project or item context with route arguments after each transition.

## Variant and failure path

A reused destination can retain state from an earlier argument. Reconcile the current route identity with its model owner and test navigating between two distinct items without destroying the activity.

## Acceptance

- Back-stack and deep-link tests reach the intended destination with matching arguments.
- Reused and restored screens cannot display stale item state under a newer route identity.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
