---
name: command-narrow-typescript-input
description: "Replace unchecked TypeScript narrowing with an observed boundary."
license: MIT
---

# Replace unchecked TypeScript narrowing with an observed boundary.

## Activation

Use when unknown external values are asserted into application types. Exclude runtime validation of unrelated trusted internal variables.

## Preparation

Prepare the task context with `./arexon command command-narrow-typescript-input "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify the externally supplied union or shape and the discriminators needed before domain behavior. Keep the value unknown until those observations are available.

2. Use the existing validator or explicit guards to narrow supported variants. Preserve absent, undefined and null semantics instead of hiding the mismatch with any or a broad cast.

3. Execute malformed and alternate-variant inputs as JavaScript callers could supply them. Run configured compiler checks separately and retain the public consumer contract.

## Acceptance

- Invalid variants are rejected before effects or callbacks.
- Annotations and runtime validation establish explicit different guarantees.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
