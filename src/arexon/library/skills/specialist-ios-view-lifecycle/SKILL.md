---
name: specialist-ios-view-lifecycle
description: "Align UIKit work with view-controller lifetimes. Use when UIKit controllers start observations, requests or child-controller transitions."
license: MIT
---

# Align UIKit work with view-controller lifetimes

## Activation

Use when UIKit controllers start observations, requests or child-controller transitions. Do not use for SwiftUI-only state changes without a UIKit lifecycle boundary.

## Procedure

1. Locate creation, appearance, disappearance and deallocation boundaries for the affected controller. Decide whether work belongs to controller lifetime, visible-screen lifetime or a longer-lived model.

2. Pair observers, delegates and timers with their intended owner. Inspect closures for retained controller cycles and avoid stopping shared application work merely because one view disappears.

3. Handle repeated appearances and interrupted presentations deliberately. Keep child-controller containment and navigation transitions aligned with UIKit lifecycle methods instead of manually simulating selected callbacks.

4. Exercise push/pop, modal dismissal and a late asynchronous response after disappearance. Verify visible state, released observers and the absence of duplicate requests after the next appearance.

## Variant and failure path

Disappearance does not always imply permanent destruction, such as a temporary covering presentation. Preserve or cancel work according to the product interaction requirement and test both return-to-screen and final-dismissal paths.

## Acceptance

- Repeated navigation does not duplicate observers, timers or view-owned requests.
- Late results and controller release preserve the intended lifetime without updating a no-longer-current screen.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
