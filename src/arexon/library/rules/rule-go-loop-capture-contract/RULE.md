---
name: rule-go-loop-capture-contract
description: "Check captured Go loop values under the supported toolchain semantics."
license: MIT
---

# Check captured Go loop values under the supported toolchain semantics.

## Activation

Apply when closures retain loop values beyond their iteration. Exclude changing unrelated loops based on an assumed language version.

## Execution

Inspect the project Go version and whether variables are declared per iteration or reassigned from an outer scope. Bind the intended value explicitly where required by the supported semantics; do not assume one historical capture rule covers every loop form.

## Verification

Run callbacks after the loop in an owned fixture and verify each sees the intended iteration identity under the actual supported toolchain.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
