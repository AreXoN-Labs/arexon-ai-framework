---
name: specialist-graphql-schema-evolution
description: "Evolve GraphQL schemas without hidden breakage. Use when GraphQL fields, arguments or resolver contracts change."
license: MIT
---

# Evolve GraphQL schemas without hidden breakage

## Activation

Use when GraphQL fields, arguments or resolver contracts change. Do not use for replacing a REST API solely because schema tooling is available.

## Procedure

1. Inspect actual operations and the schema they validate against. Distinguish changes that only add capabilities from changes to nullability, argument defaults or enum values that affect existing clients.

2. Keep resolver return shapes aligned with declared nullability. Consider how a non-null violation propagates to parent selections and whether partial data remains meaningful to a caller.

3. Bound resolver fan-out using the project existing batching and request-scope facilities. Preserve per-request ownership so cached results do not leak across unrelated execution contexts.

4. Validate representative stored operations and execute resolver success, missing-object and failure cases. Check errors and partial data together rather than treating an HTTP success response as operation success.

## Variant and failure path

Adding an enum value can break clients that assume exhaustive alternatives. Document the compatibility expectation and exercise an unknown-value strategy in the supported client instead of relying only on schema validation.

## Acceptance

- Existing supported operations validate or have an explicit migration.
- Resolver failures, null propagation and request-scoped batching are observed through actual GraphQL execution.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
