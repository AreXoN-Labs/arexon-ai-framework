---
name: specialist-dotnet-api-contracts
description: "Maintain .NET public contract compatibility. Use when C# libraries change interfaces, records, nullable annotations or serialization-facing DTOs."
license: MIT
---

# Maintain .NET public contract compatibility

## Activation

Use when C# libraries change interfaces, records, nullable annotations or serialization-facing DTOs. Do not use for replacing established application conventions without an external caller requirement.

## Procedure

1. Identify public callers and the compatibility promise: compilation, binary loading, serialized representation or behavior. Review nullable changes as caller obligations rather than assuming annotations are documentation only.

2. Keep data-transfer records separate from mutable domain objects when their versioning and ownership differ. Avoid exposing a new dependency type through a public signature unintentionally.

3. Inspect overloads, optional arguments and default interface members for changes that affect existing compiled or source callers differently. Define supported migration behavior before removing a member.

4. Compile downstream-shaped consumers and execute contract fixtures through the real public API. Include null, omitted optional values and unknown serialized fields according to the established parser policy.

## Variant and failure path

Changing a record constructor can alter both source calls and serialization binding. Verify the supported serializer configuration instead of inferring wire compatibility from matching property names.

## Acceptance

- Supported callers retain the promised compatibility or receive a concrete migration path.
- Serialization and nullable-boundary checks exercise actual inputs rather than annotations alone.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
