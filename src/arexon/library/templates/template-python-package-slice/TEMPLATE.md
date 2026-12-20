---
name: template-python-package-slice
description: "Define a bounded Python package starter with explicit public behavior, layout, and qualification."
license: MIT
---

# Python Package Slice

## Activation

Use when a new Python package slice needs an approved starter record. Exclude installing tools or scaffolding files merely by reading this template.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {purpose: text, callers: list, python_versions: evidenced list, repository_baseline: revision, dependency_policy: text, permissions: list}. Record unknown versions explicitly.

- outputs: {package_root: relative_path, public_imports: list, entry_points: list, tests: list, user_example: path, license_notice: path}. Assign an owner to each artifact.

- qualification: {success_case: observation, invalid_input: observation, cleanup_case: observation, built_artifact: digest_or_not_run, resources: limits, migration: compatibility_or_new_surface}.

1. Choose the smallest layout compatible with the existing build mechanism; do not introduce a second package system to satisfy the template.

2. Define import and entry-point checks through the eventual artifact separately from source tests. Preserve supported-runtime gaps and publication gates.

## Acceptance

- The starter identifies inputs, owned files, public seams, and observable acceptance.

- No unsupported runtime, installed behavior, or distribution claim is implied.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
