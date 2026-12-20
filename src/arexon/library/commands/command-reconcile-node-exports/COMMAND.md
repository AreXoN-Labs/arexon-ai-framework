---
name: command-reconcile-node-exports
description: "Resolve a Node import against the actual module export contract."
license: MIT
---

# Resolve a Node import against the actual module export contract.

## Activation

Use when ESM and CommonJS consumers observe different or missing exports. Exclude converting the whole repository module system.

## Preparation

Prepare the task context with `./arexon command command-reconcile-node-exports "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the failing consumer, runtime version and package export conditions. Distinguish a module specifier from a filesystem path and inspect the selected entry point.

2. Choose a supported import or require boundary and preserve asynchronous initialization where needed. Check default and named values against the actual runtime namespace.

3. Exercise every advertised consumer mode and a missing export. Verify that solving the import does not initialize two conflicting singleton instances through separate branches.

## Acceptance

- Supported consumers receive the intended exports under the native loader.
- No unsupported deep import or duplicate initialization hides the mismatch.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
