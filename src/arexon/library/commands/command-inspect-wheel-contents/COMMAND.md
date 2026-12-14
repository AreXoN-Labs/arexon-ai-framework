---
name: command-inspect-wheel-contents
description: "Inspect whether a wheel contains the promised usable package."
license: MIT
---

# Inspect whether a wheel contains the promised usable package.

## Activation

Use when a Python wheel is built or its package-data layout changed. Exclude rebuilding the interpreter or publishing the distribution.

## Preparation

Prepare the task context with `./arexon command command-inspect-wheel-contents "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the exact wheel and list the modules, resources and entry points the user path requires. Inspect distribution metadata independently from import-package names.

2. Compare archive contents with that expected set, including package resources accessed outside the repository. Identify leaked development artifacts and unexplained dependency metadata.

3. When installation is already authorized, exercise one real entry point from outside the source tree. Otherwise report archive inspection without claiming installed behavior.

## Acceptance

- Required resources and entry-point targets are present in the exact archive.
- Source imports are not presented as installed-wheel qualification.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
