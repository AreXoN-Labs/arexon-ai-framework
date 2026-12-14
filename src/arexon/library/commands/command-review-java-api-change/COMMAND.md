---
name: command-review-java-api-change
description: "Review a Java API change for realistic old callers."
license: MIT
---

# Review a Java API change for realistic old callers.

## Activation

Use when public Java signatures or interface behavior change. Exclude internal refactoring without a supported external caller.

## Preparation

Prepare the task context with `./arexon command command-review-java-api-change "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify whether the promise concerns source, binary or behavioral compatibility. Collect representative old callers, including null-sensitive overloads and generic usage.

2. Inspect erased signatures, strengthened preconditions, returned mutability and default-interface conflicts. A matching method name does not establish unchanged caller behavior.

3. Compile or execute the available downstream examples and document the migration for any intended break. Keep untested binary compatibility separate from a successful source build.

## Acceptance

- The reviewed compatibility dimension is named and evidenced.
- Null, overload and ownership changes cannot break callers silently.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
