---
name: workflow-transaction-invariant-restoration
description: "Restore a broken backend invariant across commit and uncertain acknowledgment."
license: MIT
---

# Restore a broken backend invariant across commit and uncertain acknowledgment.

## Activation

Use when partial application writes violate an accepted business rule. Exclude assuming database rollback reverses a remote effect or kills ongoing work. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Define the persisted invariant and list each write or external action. Identify transaction membership, commit ownership and the point where state can be checked independently from the returned status.

2. Reproduce a failure between meaningful steps with owned test data. Separate known rollback from a lost acknowledgment after commit before deciding whether any repeat is safe.

3. Implement the smallest valid transaction or existing reconciliation mechanism. Test normal completion, stale or competing updates where relevant, and failure around commit while preserving the logical operation identity.

4. Obtain independent review of stored-state and external-effect claims. Return bounded recovery evidence, leaving unknown external work unresolved until a qualified observation supports reconciliation rather than blindly executing the whole operation again.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- Covered persisted states satisfy the declared invariant.
- Committed, reversed and externally unknown outcomes remain distinguishable.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
