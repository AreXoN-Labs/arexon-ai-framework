---
name: command-reconcile-capability-evidence
description: "Reconcile a capability claim with exact-scope implementation and execution."
license: MIT
---

# Reconcile a capability claim with exact-scope implementation and execution.

## Activation

Use when a report could promote planned or source-only behavior into a complete feature. Exclude changing status based only on artifact or aggregate test counts.

## Preparation

Prepare the task context with `./arexon command command-reconcile-capability-evidence "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the original acceptance criterion, candidate revision and platform claim. Separate the user behavior from contracts, adapters and supporting documentation.

2. Trace implementation and observed outcomes independently across every criterion part. Preserve required skipped, blocked and unexecuted tests rather than allowing a passing source suite to erase them.

3. Propose the narrowest accurate status and wording with evidence locators. Identify the concrete gap that would justify a stronger claim without adding unrelated global gates.

## Acceptance

- Material claims bind to exact criteria and observed scope.
- Missing qualification cannot be relabeled as full completion.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
