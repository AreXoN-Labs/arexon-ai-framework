---
name: workflow-inventory-policy-revision
description: "Revise a replenishment rule through stock reconciliation, scenario testing, and monitored acceptance."
license: MIT
---

# Inventory Policy Revision

## Activation

Use when an existing inventory policy produces unexplained shortages or excess. Exclude placing orders, disposing stock, or optimizing a single cost measure blindly.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Freeze item scope, stock definitions, demand history, supplier lead times, and service needs. Reconcile physical, reserved, usable, and on-order quantities before changing rules.

2. Diagnose seasonality, intermittency, shelf life, order constraints, and unreliable observations. Decide whether the current policy is misapplied or structurally unsuitable.

3. Compare candidate reorder triggers and quantities under late delivery, spikes, and slow movement. Include shortage, holding, obsolescence, and capacity consequences with transparent assumptions.

4. Request independent review of arithmetic, scenario coherence, and operational feasibility. Preserve missing data and avoid claiming a modeled service improvement was observed.

5. Return a bounded trial proposal, monitoring measures, and recalibration triggers. Keep live purchasing and disposal under existing authority and preserve the original policy for rollback comparison.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- The revised rule follows reconciled stock and relevant demand and lead-time evidence.

- Trial acceptance and recalibration expose shortage, excess, and data-quality risks.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
