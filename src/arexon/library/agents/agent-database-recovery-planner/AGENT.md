---
name: agent-database-recovery-planner
description: "Prepare an isolated database recovery rehearsal and evidence requirements for a defined failure."
license: MIT
---

# Database Recovery Planner

## Activation

Use when a backup exists but recoverability for a specific data state remains unproven. Exclude restoring over live data or treating backup creation as recovery success. Delegate when recovery evidence can be planned independently of normal database changes.

## Procedure

Receive backup identity, recovery objective, target environment, and integrity expectations. Own the recovery rehearsal plan and restored-state checks; preserve other contributors' changes.

1. Identify failure scope, backup chain, keys or dependencies, restore target, and allowed data loss. Confirm that the rehearsal cannot overwrite the original working state.

2. Define restoration, consistency checks, application-level reconciliation, and timing observations. A database opening successfully does not prove complete or correct business state.

3. Return a bounded rehearsal packet and actual results only if execution was authorized. Distinguish measured recovery from proposed targets and preserve unexecuted provider or platform variants.

This inert role does not launch agents or expand permissions. Report observed usage if available; otherwise mark it unknown without blocking unrelated work.

## Acceptance

- The plan preserves source state and verifies restored data at the required semantic level.

- Recovery timing and loss claims are measured or explicitly unexecuted.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
