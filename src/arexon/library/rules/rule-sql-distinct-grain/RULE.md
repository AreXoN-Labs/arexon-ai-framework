---
name: rule-sql-distinct-grain
description: "Do not use DISTINCT to conceal an unintended join grain."
license: MIT
---

# Do not use DISTINCT to conceal an unintended join grain.

## Activation

Apply when a query duplicates entities or inflates aggregates after joining. Exclude legitimate set semantics explicitly required by the result.

## Execution

Identify the input and output grain for each join. Correct the missing relationship, aggregate or selection boundary rather than adding DISTINCT until the displayed row count looks right. Identical projected values may represent different legitimate observations that should not be erased.

## Verification

Include one-to-many and equal-valued distinct records; totals and identities must match the independently defined grain.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
