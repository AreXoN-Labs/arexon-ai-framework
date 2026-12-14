---
name: procedure-owned-change-preview
description: "Preview an owned multi-file change before explicit publication."
license: MIT
---

# Preview an owned multi-file change before explicit publication.

## Activation

Use explicitly when the caller requests a scoped filesystem change through the existing lifecycle. Do not use for writing arbitrary paths or replacing a user's modified baseline. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Collect the exact expected prior bytes and proposed bytes as Change values. Use OwnedChanges in src/arexon/workflows/operations.py with the caller's owned root and operation identity, retaining standard platform controls.

2. Create a plan with the intended publication_order when references depend on earlier bodies. Review the detached change description and scope; a plan is not a request to widen filesystem access.

3. Apply only within the already authorized task. Preserve every diagnostic outcome and stop if current bytes conflict with the expected baseline instead of regenerating a new baseline around the conflict.

4. Inspect the actual result and required published files. If an interruption occurs, keep the same operation identity for reconciliation; preview success or a saved plan is not evidence that publication completed.

## Acceptance

- The preview describes the exact scoped prior and proposed content.
- Publication and conflicts are observed separately from planning.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
