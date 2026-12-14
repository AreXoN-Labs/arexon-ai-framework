---
name: command-finalize-upload-safely
description: "Finalize a completed upload without publishing partial content."
license: MIT
---

# Finalize a completed upload without publishing partial content.

## Activation

Use when backend upload streams write owned staging and final destinations. Exclude executing uploaded content or changing filesystem permissions.

## Preparation

Prepare the task context with `./arexon command command-finalize-upload-safely "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify input ownership, byte limits and the exact publication point. Reproduce disconnect after a partial write and inspect both staging and final paths.

2. Publish only after complete input validation and owned resource finalization. Preserve unrelated existing destinations and retain honest partial-state diagnostics when cleanup fails.

3. Test empty, oversized and malformed input plus retry after a lost response. Reconcile conflicting final content using existing operation identity instead of blind replacement.

## Acceptance

- Incomplete or rejected content never appears as a completed artifact.
- Existing user files and uncertain retry outcomes remain preserved.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
