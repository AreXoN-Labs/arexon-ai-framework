---
name: specialist-android-lifecycle
description: "Observe Android data within the intended lifecycle. Use when Android activities, fragments or view models collect data and own asynchronous work."
license: MIT
---

# Observe Android data within the intended lifecycle

## Activation

Use when Android activities, fragments or view models collect data and own asynchronous work. Do not use for using lifecycle-aware collection as a substitute for domain state persistence.

## Procedure

1. Identify whether work belongs to an activity, fragment view, fragment instance or view model. Keep references to destroyed views out of longer-lived collectors and callbacks.

2. Collect observable state through the project lifecycle-aware pattern. Distinguish stopping observation from cancelling the producer when the upstream source is shared by other consumers.

3. Handle recreation and navigation return without registering duplicate observers. Preserve durable identifiers or saved state explicitly where process or configuration recreation requires them.

4. Exercise view destruction, configuration change and returning from a background state through available Android tests. Observe collector count and rendered values rather than assuming lifecycle annotations prove correct behavior.

## Variant and failure path

A fragment can survive while its view is destroyed. Bind view updates to the view lifecycle and clear owned bindings at that boundary, then test recreating the view without recreating the fragment instance.

## Acceptance

- Destroyed views receive no later updates and recreated views obtain current state once.
- Observation ownership and supported restoration behavior are demonstrated without confusing an in-memory view model with durable process recovery.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
