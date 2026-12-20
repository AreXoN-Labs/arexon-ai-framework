---
name: rule-fault-injection-boundary
description: "Inject failure where the claimed partial effect can really occur."
license: MIT
---

# Inject failure where the claimed partial effect can really occur.

## Activation

Apply when recovery tests claim to cover a staging or commit window. Exclude throwing before any work and calling it rollback coverage.

## Execution

Place the controlled fault after the relevant observable step, with an explicit operation identity. Inspect actual prior, staged and published state rather than a manually forged terminal status. Keep synthetic fault injection separate from power-loss or crash-durability qualification.

## Verification

Verify the fixture reaches the intended window and that reconciliation reports its actual effects without blind replay.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
