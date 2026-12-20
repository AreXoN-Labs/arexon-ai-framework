---
name: template-infrastructure-change-packet
description: "Prepare an infrastructure change starter centered on exact plans, state, and recovery boundaries."
license: MIT
---

# Infrastructure Change Packet

## Activation

Use when an authorized infrastructure proposal needs reviewable execution prerequisites. Exclude applying plans or creating credentials by reading the record.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {configuration_revision: revision, provider_versions: list, state_identity: text, approved_target: record, existing_drift: list, authority: record}.

- outputs: {plan_identity: digest, resource_changes: table, access_changes: list, persistent_data: list, rollback_route: record, operator_steps: path}.

- qualification: {plan_review: result, replacement_case: observation, partial_apply: recovery_plan, state_reconciliation: observation, resources: limits, migration: dependency_order}.

1. Separate intended changes from drift and unknown computed values. Identify replacements, deletions, persistent resources, and access changes before judging the plan acceptable.

2. Use existing state and recovery mechanisms and preserve live apply gates. A reviewed plan cannot establish actual environment convergence or successful deployment.

## Acceptance

- Consequential changes, dependencies, and recovery prerequisites are explicit.

- The packet distinguishes plan evidence from applied and observed infrastructure state.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
