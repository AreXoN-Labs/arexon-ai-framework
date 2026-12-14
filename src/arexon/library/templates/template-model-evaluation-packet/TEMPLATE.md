---
name: template-model-evaluation-packet
description: "Define a model evaluation starter with frozen tasks, independence, metrics, and failure analysis."
license: MIT
---

# Model Evaluation Packet

## Activation

Use when a model candidate needs a decision-ready evaluation contract. Exclude training against held-out answers or claiming deployment quality from a plan.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {candidate: digest, baseline: digest, evaluation_population: definition, split_rules: record, tasks: frozen_ids, deployment_context: text}.

- outputs: {protocol: path, predictions: path, metric_table: path, error_slices: list, calibration_report: optional_path, decision_record: path}.

- qualification: {leakage_check: observation, baseline_comparison: observation, negative_cases: observation, uncertainty: method, resources: limits, migration: deployment_prerequisites}.

1. Freeze decision criteria and held-out boundaries before inspecting outcomes. Choose metrics that reflect actual error consequences rather than optimizing an easy aggregate score.

2. Record model, data, preprocessing, tool, and usage identities. Report actual resource counters where available, unknown otherwise; missing counters do not invalidate unrelated quality evidence.

## Acceptance

- The packet preserves evaluation independence and clear decision criteria.

- Failure slices, uncertainty, resource scope, and deployment prerequisites are explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
