---
name: command-reconcile-repeated-api-effects
description: "Reconcile duplicate API submissions by operation identity."
license: MIT
---

# Reconcile duplicate API submissions by operation identity.

## Activation

Use when retries or concurrent submissions can duplicate an application effect. Exclude assuming a repeated request body alone establishes safe replay.

## Preparation

Prepare the task context with `./arexon command command-reconcile-repeated-api-effects "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Define the key scope, caller identity and request fingerprint. Identify first submission, compatible repeat, conflicting payload and operation still in progress.

2. Inspect the current receipt and actual effect boundary before executing again. Keep effect/result-recording uncertainty explicit when the existing persistence mechanism cannot coordinate them atomically.

3. Test concurrent duplicates and failure between effect and receipt. Verify observable effects rather than only checking whether repeated calls return the same response status.

## Acceptance

- Compatible repeated operations avoid duplicate effects in the qualified scope.
- Conflicts and uncertain completion cannot become false successful receipts.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
