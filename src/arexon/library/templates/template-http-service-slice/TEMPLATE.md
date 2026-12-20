---
name: template-http-service-slice
description: "Define an HTTP service slice with request, response, effect, and recovery contracts."
license: MIT
---

# Http Service Slice

## Activation

Use when a bounded service endpoint needs a concrete project starter. Exclude starting a server or selecting a deployment platform automatically.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {user_goal: text, callers: list, authentication_context: text, request_examples: list, effect_owner: role, supported_stack: evidenced_version}.

- outputs: {route: method_and_path, request_schema: record, response_variants: list, error_contract: list, implementation_paths: list, examples: list}.

- qualification: {normal_flow: observation, invalid_request: observation, unauthorized: observation, duplicate_request: observation, partial_failure: observation, resources: limits, migration: caller_plan}.

1. Decide where validation, authorization, idempotency, and transaction boundaries live before choosing handler structure. Reuse the repository server conventions.

2. Separate in-process handler evidence from actual network and deployed behavior. Record recovery and compatibility decisions for side effects before allowing retries.

## Acceptance

- The starter describes caller-visible success, failure, authority, and duplicate-effect behavior.

- Owned artifacts, resource assumptions, and caller migration are explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
