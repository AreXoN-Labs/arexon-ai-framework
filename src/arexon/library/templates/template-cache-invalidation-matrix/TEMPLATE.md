---
name: template-cache-invalidation-matrix
description: "Specify cache reuse and invalidation by semantic input dimension."
license: MIT
---

# Specify cache reuse and invalidation by semantic input dimension.

## Activation

Use when a derived result or decision cache changes its key or reuse policy. Exclude persisting approval tickets or using cache hits as current authorization. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- cache: {purpose, output_identity, retained_data, capacity, eviction_policy}.
- dimensions: [{input, version_or_digest, scope, change_event, affected_entries}].
- checks: {true_repeat, changed_source, changed_task, changed_policy, withdrawal, unaffected_entry}.

1. List inputs that can alter the result, including project scope and algorithm revision where relevant. Identify targeted descendants rather than clearing all unrelated data without a reason.

2. Give each dimension a discriminating stale-result case and expected invalidation. Keep source-byte verification and access checks active wherever the actual reader contract requires them, even on a decoded-data cache hit. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- Reuse is permitted only under the declared current semantic identity.
- Withdrawal and scope changes cannot resurrect stale derived information or authority.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
