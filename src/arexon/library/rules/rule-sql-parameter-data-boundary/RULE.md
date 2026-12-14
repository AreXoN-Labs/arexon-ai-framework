---
name: rule-sql-parameter-data-boundary
description: "Bind SQL values as data rather than interpolated query syntax."
license: MIT
---

# Bind SQL values as data rather than interpolated query syntax.

## Activation

Apply when external values enter executable SQL. Exclude assuming parameter binding can substitute table names or SQL operators.

## Execution

Use the existing driver parameter mechanism for values. Select identifiers or query structures from an explicit supported program-owned set when needed; value placeholders do not make arbitrary identifier text safe. Preserve the intended NULL and type behavior rather than adding ad hoc quoting.

## Verification

Pass inert SQL-like strings through an owned database fixture and verify they remain values with no additional statement or predicate effect.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
