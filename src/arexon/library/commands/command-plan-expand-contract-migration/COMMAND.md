---
name: command-plan-expand-contract-migration
description: "Plan schema evolution across mixed application versions."
license: MIT
---

# Plan schema evolution across mixed application versions.

## Activation

Use when old and new application versions must coexist during a schema change. Exclude removing an old field immediately after adding its replacement.

## Preparation

Prepare the task context with `./arexon command command-plan-expand-contract-migration "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify current readers, writers and the versions that can overlap. Define compatibility at each stage rather than only the final target schema.

2. Plan additive expansion, any bounded backfill and transition observation. Specify when old usage has ceased and what evidence permits contraction.

3. Test representative old/new access and interrupted migration states in the approved environment. Record irreversible steps and rollback limits before the final removal.

## Acceptance

- Every coexistence stage has a supported read/write contract.
- Contraction depends on observed readiness rather than deployment optimism.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
