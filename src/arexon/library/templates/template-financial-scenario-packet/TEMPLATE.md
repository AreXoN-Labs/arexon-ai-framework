---
name: template-financial-scenario-packet
description: "Define an operational financial-scenario starter with transparent inputs, timing, and uncertainty."
license: MIT
---

# Financial Scenario Packet

## Activation

Use when a bounded business decision needs a reproducible financial planning model. Exclude personal investment advice, audit assurance, or transaction approval.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {entity: text, currency: code, period: interval, source_records: list, opening_state: record, assumptions: typed_table}.

- outputs: {model_path: relative_path, base_case: table, downside_case: table, upside_case: table, reconciliation: table, decision_notes: path}.

- qualification: {unit_check: observation, balance_check: observation, timing_check: observation, sensitivity: ranked_drivers, resources: bounds, refresh_trigger: condition}.

1. Separate observed values, estimates, and assumptions and keep cash, accrual, and noncash concepts distinct. Use current primary evidence for consequential tax, financial, or contractual details.

2. Build coherent scenarios rather than changing every variable independently into an impossible case. Keep recommended decisions separate from authority to pay, borrow, price, or invest.

## Acceptance

- The model starter supports reproducible arithmetic with visible units and source dates.

- Sensitivity, high-stakes evidence limits, and decision authority remain explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
