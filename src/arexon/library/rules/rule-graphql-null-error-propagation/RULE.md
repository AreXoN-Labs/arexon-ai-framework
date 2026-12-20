---
name: rule-graphql-null-error-propagation
description: "Review GraphQL null propagation at the parent selection boundary."
license: MIT
---

# Review GraphQL null propagation at the parent selection boundary.

## Activation

Apply when resolver values or schema nullability change. Exclude equating an HTTP success code with GraphQL operation success.

## Execution

Trace how an invalid non-null field affects its parent and available partial data. Keep resolver return semantics aligned with the actual schema and supported client operations. Do not change nullability merely to suppress errors while leaving callers to infer a missing required value.

## Verification

Execute a missing-object or resolver-failure fixture and inspect both data and errors through the real GraphQL adapter where available.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
