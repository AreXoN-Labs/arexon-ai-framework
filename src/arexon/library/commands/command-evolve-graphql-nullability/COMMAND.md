---
name: command-evolve-graphql-nullability
description: "Evolve GraphQL fields without hiding null-propagation breakage."
license: MIT
---

# Evolve GraphQL fields without hiding null-propagation breakage.

## Activation

Use when GraphQL fields or arguments change presence and nullability. Exclude replacing another API protocol without a concrete requirement.

## Preparation

Prepare the task context with `./arexon command command-evolve-graphql-nullability "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the schema and representative stored client operations. Identify whether the change adds capability or strengthens a requirement on old callers or resolvers.

2. Trace missing values and resolver errors through non-null propagation. Check enum assumptions and argument defaults against the clients actually supported.

3. Validate old operations and execute partial-data and missing-object cases. Preserve operation errors separately from an HTTP success code and inspect request-scoped resolver caching.

## Acceptance

- Supported existing operations retain valid meaning or receive explicit migration.
- Null propagation and partial data are observed rather than inferred from schema syntax.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
