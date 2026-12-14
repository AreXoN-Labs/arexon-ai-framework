---
name: specialist-java-api-evolution
description: "Evolve Java library APIs compatibly. Use when Java public classes, interfaces or method signatures change."
license: MIT
---

# Evolve Java library APIs compatibly

## Activation

Use when Java public classes, interfaces or method signatures change. Do not use for introducing framework-wide abstraction layers for one internal refactor.

## Procedure

1. List supported downstream callers and whether compatibility means source, binary or behavioral compatibility. Inspect overload resolution and erased generic signatures before choosing a new method shape.

2. Preserve nullability, ownership and exception semantics deliberately. A method that keeps the same name can still break callers by strengthening preconditions or changing mutability of returned collections.

3. Check interface additions and default-method conflicts across existing implementations. Use a separate capability interface when only some providers can satisfy a new operation honestly.

4. Compile representative old callers where the repository supports that check, then execute behavioral contract tests. Keep deprecation migration examples aligned with actual supported signatures.

## Variant and failure path

Adding an overload can make a formerly valid null call ambiguous. Include representative overload-sensitive callers and generic use sites rather than checking only the updated implementation module.

## Acceptance

- The supported compatibility dimension is named and verified with downstream-shaped examples.
- Old and new caller behaviors do not diverge silently on null, exceptions or returned object ownership.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
