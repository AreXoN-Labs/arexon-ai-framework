---
name: template-mobile-offline-slice
description: "Define a mobile offline slice with local state, synchronization, and lifecycle recovery."
license: MIT
---

# Mobile Offline Slice

## Activation

Use when a mobile feature must function across disconnection and recreation. Exclude claiming cross-platform support or selecting synchronization infrastructure automatically.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {platform: evidenced_version, user_task: text, local_data: record, network_contract: record, lifecycle_requirements: list, privacy_constraints: list}.

- outputs: {local_states: list, sync_states: list, conflict_policy: record, screen_owners: map, persistence_paths: list, status_content: map}.

- qualification: {offline_task: observation, reconnect: observation, process_recreation: observation, conflicting_update: observation, resources: limits, migration: persisted_state_plan}.

1. Distinguish cached display, durable user intent, pending effects, and confirmed remote state. Choose conflict and retry behavior before promising automatic synchronization.

2. Define actual device or simulator evidence and unexecuted variants. Preserve user input and avoid duplicate remote effects after interruption or replay.

## Acceptance

- The starter specifies durable state and synchronization semantics across lifecycle boundaries.

- Conflict, retry, resource, and persisted-state migration decisions are explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
