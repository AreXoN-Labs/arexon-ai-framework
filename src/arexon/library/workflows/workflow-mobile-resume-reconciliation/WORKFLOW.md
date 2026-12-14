---
name: workflow-mobile-resume-reconciliation
description: "Reconcile a mobile task after interruption across local intent, remote effects, and lifecycle restoration."
license: MIT
---

# Mobile Resume Reconciliation

## Activation

Use when a mobile flow resumes with stale state or duplicated work. Exclude claiming all-device support from one simulator case.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Define the interrupted task and separate durable input, cached display, pending operations, and confirmed remote state. Identify exact lifecycle boundaries and supported platform conditions.

2. Choose restoration and reconciliation rules for each state. If remote completion is unknown, use existing idempotency or verification rather than blindly replaying the operation.

3. Implement the assigned lifecycle seam and test backgrounding, recreation, disconnection, and conflicting updates within available tools. Preserve user intent when stale callbacks arrive.

4. Obtain independent review of state ownership, duplicate effects, and customer-visible status. A memory-only retained value cannot stand in for a durable restoration guarantee.

5. Return observed device or simulator outcomes and pending platform checks. Keep persisted-state migration and rollout gated until their own evidence and authorization exist.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- Required intent survives covered interruptions and reconciles with remote state honestly.

- Restoration evidence identifies exact lifecycle and device conditions without unsupported generalization.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
