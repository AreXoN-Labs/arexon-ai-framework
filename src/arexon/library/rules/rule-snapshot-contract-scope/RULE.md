---
name: rule-snapshot-contract-scope
description: "Use snapshots for a declared observable contract rather than incidental output."
license: MIT
---

# Use snapshots for a declared observable contract rather than incidental output.

## Activation

Apply when a test records large serialized or rendered snapshots. Exclude replacing focused behavior checks with automatic bulk snapshots.

## Execution

Exclude unstable timestamps and generated identities only when they are irrelevant to the contract. Keep meaningful order, error category and required fields observable. Review snapshot changes for behavioral meaning rather than accepting a new blob because formatting changed.

## Verification

Add a small assertion for the consequence the snapshot protects; an incidental reorder should not hide a missing required outcome.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
