---
name: template-security-boundary-packet
description: "Define a bounded security assessment starter with assets, authority, entry points, and negative cases."
license: MIT
---

# Security Boundary Packet

## Activation

Use when a concrete feature changes an actual trust boundary. Exclude broad unauthorized probing or treating a template as security certification.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {feature_scope: text, assets: list, principals: list, entry_points: list, existing_permissions: record, synthetic_fixtures: list}.

- outputs: {trust_map: path, abuse_cases: list, enforcement_points: map, evidence_records: path, findings: table, remediation_owners: map}.

- qualification: {allowed_case: observation, denied_case: observation, malformed_input: observation, partial_effect: observation, resources: limits, migration: policy_transition_plan}.

1. Distinguish authentication, authorization, input interpretation, and effect boundaries. Select negative cases from actual threats and constrain them to authorized synthetic resources.

2. Preserve sensitive evidence handling and exact tested entry points. Unexecuted paths remain unqualified; remediation or live permission changes need their existing authorization.

## Acceptance

- The starter maps a real boundary to meaningful positive and negative checks.

- Evidence scope, data handling, policy migration, and execution authority are explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
