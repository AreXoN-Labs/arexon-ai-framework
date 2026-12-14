---
name: rule-migration-coexisting-readers
description: "Preserve supported old and new readers during a staged migration."
license: MIT
---

# Preserve supported old and new readers during a staged migration.

## Activation

Apply when schema changes overlap application versions. Exclude removing legacy fields solely because new code has been deployed once.

## Execution

Identify the coexistence interval and what each writer produces. Make expansion and backfill observable before contraction, and retain old access until the declared readiness evidence exists. A migrated development database does not establish that every live consumer has crossed the boundary.

## Verification

Exercise representative old/new reads and writes at each supported stage, including interrupted backfill and rollback limits.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
