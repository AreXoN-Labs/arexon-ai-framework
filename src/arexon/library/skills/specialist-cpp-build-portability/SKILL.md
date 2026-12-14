---
name: specialist-cpp-build-portability
description: "Preserve portable C++ target builds. Use when C++ build targets, compiler flags or platform-specific source selection change."
license: MIT
---

# Preserve portable C++ target builds

## Activation

Use when C++ build targets, compiler flags or platform-specific source selection change. Do not use for rewriting a build system or upgrading every compiler without a scoped requirement.

## Procedure

1. Inspect target-level language standards, include paths and linked dependencies. Separate private implementation requirements from interface requirements propagated to downstream targets.

2. Locate platform-specific assumptions in headers, feature macros and filesystem behavior. Prefer existing feature checks over guessing capabilities solely from an operating-system name.

3. Keep generated files and build outputs outside source inputs. Check configuration-specific flags so a successful debug build does not hide release-only omissions or undefined configuration variables.

4. Build affected targets through the project existing toolchain files and presets. Exercise downstream linkage and record unavailable compilers or platforms as untested rather than assuming flag compatibility.

## Variant and failure path

A transitive include can make a target compile until another dependency changes. Verify direct includes and public link requirements, especially when converting a static library to shared linkage or exporting package metadata.

## Acceptance

- Target requirements are scoped correctly and supported local configurations build reproducibly.
- No untested platform claim is inferred from conditional compilation or a single compiler accepting the code.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
