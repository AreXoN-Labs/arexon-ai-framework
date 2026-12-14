---
name: rule-sql-outerjoin-filter-placement
description: "Keep outer-join filters at the boundary that preserves intended unmatched rows."
license: MIT
---

# Keep outer-join filters at the boundary that preserves intended unmatched rows.

## Activation

Apply when a SQL query adds predicates on an optional joined side. Exclude mechanically moving every filter into the join.

## Execution

Define which left-side rows must survive when no related row matches. A WHERE predicate on a nullable joined field can eliminate them; put the condition according to the actual population contract, not a universal stylistic rule. Preserve distinctions between unmatched rows and matched rows with NULL values.

## Verification

Use fixtures for no match, matching NULL and matching non-NULL values and reconcile the intended result population.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
