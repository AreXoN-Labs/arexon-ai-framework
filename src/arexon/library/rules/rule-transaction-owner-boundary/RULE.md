---
name: rule-transaction-owner-boundary
description: "Give one operation owner responsibility for the transaction outcome."
license: MIT
---

# Give one operation owner responsibility for the transaction outcome.

## Activation

Apply when several helpers can commit or roll back the same operation. Exclude assuming multiple backends share one atomic transaction.

## Execution

Keep commit decisions at the boundary that knows whether the required work completed. Lower helpers should not independently commit unrelated partial work unless the contract explicitly defines staged durability. Describe effects outside the transaction separately rather than implying database rollback covers them.

## Verification

Inject failure between helper steps and inspect actual persisted state, preserving any deliberately durable partial outcome.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
