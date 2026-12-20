---
name: command-review-c-abi-layout
description: "Review a C ABI boundary for layout and ownership drift."
license: MIT
---

# Review a C ABI boundary for layout and ownership drift.

## Activation

Use when exported C-compatible declarations or structures change. Exclude loading unverified native artifacts to guess a calling convention.

## Preparation

Prepare the task context with `./arexon command command-review-c-abi-layout "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin supported headers, calling conventions and target architecture assumptions. List which structures have public layout and which resources are accessed through opaque handles.

2. Check widths, alignment, symbol exports and allocation/release pairs. Keep language exceptions from crossing the ABI and inspect old-sized structure compatibility.

3. Exercise an available foreign-shaped caller and failure return. Report declaration review separately from real loaded-library behavior on platforms not actually tested.

## Acceptance

- The ABI surface has explicit layouts and ownership pairs.
- Foreign callers cannot receive invalid handles or unhandled language unwinding.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
