---
name: procedure-module-boundary-refactor
description: "Refactor one module boundary while preserving caller behavior."
license: MIT
---

# Refactor one module boundary while preserving caller behavior.

## Activation

Use when a concrete dependency or ownership problem justifies extracting responsibilities. Exclude rewriting the architecture or abstracting a single implementation speculatively. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Identify the current callers and the responsibility that is in the wrong module. State the observable behavior, ownership and compatibility that must survive the move.

2. Map imports and initialization effects before extracting code. Choose the narrowest interface that resolves the demonstrated dependency problem, keeping configuration and adapters separate from pure domain behavior.

3. Move the assigned responsibility with existing tools and test representative old callers, errors and resource lifetime. Check import-time behavior so extraction cannot silently create duplicate state or a new dependency cycle.

4. Review the final dependency direction and public exports independently where required. Remove only obsolete owned paths and document intentional compatibility changes; a shorter file is not evidence that the new boundary is better.

## Acceptance

- Supported callers retain the promised behavior and ownership.
- The refactor removes the stated dependency problem without hidden initialization changes.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
