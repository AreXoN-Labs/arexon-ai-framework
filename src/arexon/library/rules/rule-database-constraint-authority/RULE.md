---
name: rule-database-constraint-authority
description: "Enforce concurrent database invariants at a qualified persistence boundary."
license: MIT
---

# Enforce concurrent database invariants at a qualified persistence boundary.

## Activation

Apply when uniqueness or relational integrity must survive competing writers. Exclude adding constraints unrelated to the requested business contract.

## Execution

Use the supported database constraint or equivalent coordinated mechanism for invariants that preflight reads cannot protect alone. Keep application validation for useful errors, but do not infer atomic uniqueness from a read-then-insert sequence. Map constraint failure without pretending no earlier separate effects occurred.

## Verification

Coordinate two conflicting writes in owned data and verify the persistence invariant plus the losing caller outcome.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
