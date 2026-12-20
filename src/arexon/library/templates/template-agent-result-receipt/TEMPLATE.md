---
name: template-agent-result-receipt
description: "Record a contributor result with artifact and evidence boundaries."
license: MIT
---

# Record a contributor result with artifact and evidence boundaries.

## Activation

Use when a worker returns code or analysis for integration. Exclude treating a completion message as independent acceptance. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- result: {assignment_id, author, artifact_paths, artifact_digests, baseline_revision}.
- evidence: [{requirement, observed_result, command_or_source, locator, limits}].
- integration: {current_conflicts, interface_changes, unknown_effects, required_review, next_action}.

1. Reconcile the returned ownership and acceptance with actual files before marking integration complete. Keep source reasoning, synthetic fixtures and installed observations as separate evidence classes.

2. Identify which checks remain current after combining other contributors' changes. Do not copy a worker's self-review into independent-review status or round missing required evidence into an optimistic completion percentage. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The receipt supports exact-artifact integration and reproducible claim scope.
- Concurrent changes, missing checks and independent review remain visible.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
