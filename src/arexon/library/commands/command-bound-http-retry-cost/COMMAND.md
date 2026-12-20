---
name: command-bound-http-retry-cost
description: "Bound HTTP retries without repeating uncertain effects."
license: MIT
---

# Bound HTTP retries without repeating uncertain effects.

## Activation

Use when a client retries failures without classifying effect uncertainty. Exclude blanket retrying arbitrary operations until one succeeds.

## Preparation

Prepare the task context with `./arexon command command-bound-http-retry-cost "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Classify connection failures, response statuses and partial-body timeouts. Identify whether each case establishes no effect or leaves processing uncertain.

2. Apply an explicit attempt and elapsed-time budget through the existing client. Preserve operation identity, caller cancellation and response-body cleanup across attempts.

3. Test a lost response after server acceptance, a non-retryable status and slow partial output. Record all attempts so final success cannot erase earlier cost or uncertain effects.

## Acceptance

- Attempts and total duration remain bounded under tested failures.
- Unsafe repetition is rejected or reconciled instead of silently replayed.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
