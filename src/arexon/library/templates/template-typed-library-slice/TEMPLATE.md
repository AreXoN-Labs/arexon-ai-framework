---
name: template-typed-library-slice
description: "Plan a typed library surface with ownership, errors, compatibility, and consumer examples."
license: MIT
---

# Typed Library Slice

## Activation

Use when a reusable library slice needs an explicit consumer contract. Exclude choosing a language or creating a package release without scope.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {consumer_tasks: list, selected_language: evidenced_choice, supported_versions: list, ownership_needs: record, existing_api: optional_record}.

- outputs: {public_symbols: list, input_types: record, result_types: record, error_variants: list, examples: list, implementation_files: list}.

- qualification: {valid_use: observation, invalid_boundary: observation, lifetime_case: observation, compatibility_case: observation, resources: limits, migration: caller_steps}.

1. Keep public types aligned with real consumer needs and separate invalid external values from trusted internal invariants. Avoid exposing incidental implementation detail.

2. Review changes through representative callers, including error handling and resource ownership. Treat compilation and semantic compatibility as distinct forms of evidence.

## Acceptance

- The library surface has explicit types, errors, ownership, and representative consumer examples.

- Compatibility and resource assumptions have observable checks and migration decisions.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
