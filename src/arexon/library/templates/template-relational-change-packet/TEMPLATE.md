---
name: template-relational-change-packet
description: "Prepare a relational change starter with compatibility, reconciliation, and recovery decisions."
license: MIT
---

# Relational Change Packet

## Activation

Use when an approved database change needs a concrete execution packet. Exclude running migrations or weakening provider admission requirements.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {provider: exact_version, schema_baseline: revision, data_scope: record, callers: list, maintenance_constraints: list, authority: record}.

- outputs: {forward_change: path_or_plan, compatibility_states: list, reconciliation_queries: list, recovery_route: record, application_changes: list}.

- qualification: {old_caller: observation, new_caller: observation, interrupted_change: observation, restored_state: observation, resources: limits, migration: phase_order}.

1. Choose expand-contract phases or another justified compatibility path before writing irreversible steps. Reuse the project migration mechanism and record locking assumptions.

2. Define semantic data reconciliation beyond row counts and separate a proposed rollback from an actually tested restore. Preserve provider and platform evidence limits.

## Acceptance

- The packet describes safe phase ordering and exact data acceptance criteria.

- Partial effects, recovery, resource impact, and caller compatibility remain explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
