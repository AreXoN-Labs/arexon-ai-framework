---
name: command-remove-rust-lifetime-clone
description: "Remove an unnecessary Rust clone without changing ownership semantics."
license: MIT
---

# Remove an unnecessary Rust clone without changing ownership semantics.

## Activation

Use when a concrete Rust borrow conflict led to a costly clone. Exclude unsafe lifetime extension or speculative micro-optimization.

## Preparation

Prepare the task context with `./arexon command command-remove-rust-lifetime-clone "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify the cloned value owner and the borrow whose lifetime creates the conflict. Check whether a caller actually needs owned data or only a bounded view.

2. Narrow the borrow scope, split disjoint state or move the value at its real transfer point. Retain a clone when the public contract genuinely requires independent ownership.

3. Compile supported callers and test failure cleanup and stored-result lifetime. Measure the targeted copy only if an available workload supports a meaningful comparison.

## Acceptance

- The change preserves valid ownership and caller-visible identity.
- No unsafe escape or dangling borrowed result replaces the clone.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
