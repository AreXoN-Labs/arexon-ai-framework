---
name: rule-cpp-rule-of-zero-owner
description: "Keep C++ ownership operations consistent as one contract."
license: MIT
---

# Keep C++ ownership operations consistent as one contract.

## Activation

Apply when a class manually declares a destructor or copy/move operation. Exclude adding custom special members to a simple value unnecessarily.

## Execution

Prefer established RAII member types that supply correct lifetime behavior. If custom ownership requires special members, inspect the whole copy/move/destruction set and moved-from invariant rather than adding only the operation currently demanded by compilation.

## Verification

Exercise copy or its deliberate prohibition, move, self-assignment where supported and destruction after failure using the project existing test tools.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
