---
name: template-browser-task-flow
description: "Define a browser task-flow starter spanning state, navigation, content, and recovery."
license: MIT
---

# Browser Task Flow

## Activation

Use when a bounded web interaction needs an implementation-ready experience contract. Exclude rebranding the product or generating an entire frontend application.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {user_task: text, existing_stack: version, brand_constraints: list, data_contract: record, viewport_examples: list, accessibility_needs: list}.

- outputs: {states: list, transitions: list, url_state: record, component_owners: map, content_variants: map, implementation_paths: list}.

- qualification: {keyboard_task: observation, history_task: observation, slow_response: observation, server_error: observation, resources: limits, migration: existing_flow_mapping}.

1. Assign state and side-effect ownership before splitting components. Keep the primary task and actual data visible across loading, empty, failed, and successful states.

2. Define browser evidence separately from mocked component checks. Preserve form input and navigation semantics when requests fail or responses arrive out of order.

## Acceptance

- The starter maps states and transitions to a complete user task.

- Acceptance covers accessibility, history, asynchronous errors, and existing-flow compatibility.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
