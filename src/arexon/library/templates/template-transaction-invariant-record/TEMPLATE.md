---
name: template-transaction-invariant-record
description: "Describe an operation invariant across transactions and external effects."
license: MIT
---

# Describe an operation invariant across transactions and external effects.

## Activation

Use when a backend operation can fail between related writes. Exclude assuming a database rollback reverses a remote side effect. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- operation: {identity, caller_scope, invariant, expected_version}.
- effects: [{step, resource, transaction_owner, commit_point, rollback_support}].
- failures: {before_commit, after_commit, lost_acknowledgment, reconciliation_route, evidence}.

1. Enumerate every meaningful write and external action in execution order. Make transaction membership explicit and identify where the invariant can be observed independently of the function's returned status.

2. Define success, rejected input and uncertain completion through actual state examples. Preserve the same logical operation identity for reconciliation rather than treating an exception as permission to replay everything. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The invariant covers all relevant persisted state and effect boundaries.
- Rollback and unknown external completion have distinct evidenced outcomes.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
