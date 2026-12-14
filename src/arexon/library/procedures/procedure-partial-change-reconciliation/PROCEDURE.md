---
name: procedure-partial-change-reconciliation
description: "Reconcile an interrupted owned change without blind replay."
license: MIT
---

# Reconcile an interrupted owned change without blind replay.

## Activation

Use explicitly when an OwnedChanges operation reports partial or uncertain publication. Do not use for assigning a new operation ID merely to bypass an existing uncertain effect. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Recover the original Change set, owner, operation ID and publication sequence from the caller's evidence. Use the existing OwnedChanges lifecycle in src/arexon/workflows/operations.py rather than independently rewriting files.

2. Reconstruct the matching plan through plan with recovery=True and the exact publication_order. Preserve conflicts if current bytes or the journal disagree with that planned operation.

3. Call reconcile to observe completed and pending publication. Choose rollback only when the caller's authorized recovery decision requires it, and verify that rollback still matches owned prior and current state.

4. Report reconciled, partial, conflict or rollback outcomes with their actual file observations. Do not retry unknown external actions or claim that restoring owned files reverses effects outside this lifecycle.

## Acceptance

- Recovery uses the same operation identity and publication sequence.
- Uncertain external effects and filesystem conflicts remain explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
