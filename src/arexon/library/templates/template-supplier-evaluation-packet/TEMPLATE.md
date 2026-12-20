---
name: template-supplier-evaluation-packet
description: "Define a supplier evaluation starter with comparable scope, mandatory gates, and tradeoff evidence."
license: MIT
---

# Supplier Evaluation Packet

## Activation

Use when multiple supplier offers need a transparent decision packet. Exclude issuing an award or claiming legal procurement compliance.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {buying_need: text, specification: revision, offers: identities, mandatory_gates: list, criteria: weighted_table, authority: record}.

- outputs: {normalized_scope: table, evidence_scorecard: table, exclusions: list, clarification_questions: list, sensitivity: table, recommendation: path}.

- qualification: {scope_comparability: check, mandatory_gate: check, cost_reconciliation: check, evidence_support: check, resources: bounds, transition_plan: record}.

1. Separate disqualifying requirements from comparative preferences before scoring. Include lifecycle cost and transferred obligations so an attractive headline price does not conceal missing work.

2. Test sensitivity to uncertain weights and costs and preserve unverified vendor statements. Contractual conclusions need current authoritative evidence or qualified review; selection and commitment remain gated.

## Acceptance

- Offers are compared consistently with supported scoring and explicit mandatory gates.

- Unknowns, lifecycle costs, transition needs, and award authority are visible.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
