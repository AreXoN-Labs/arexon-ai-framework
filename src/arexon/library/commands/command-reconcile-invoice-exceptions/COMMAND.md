---
name: command-reconcile-invoice-exceptions
description: "Reconcile an invoice without silently approving disputed amounts."
license: MIT
---

# Reconcile an invoice without silently approving disputed amounts.

## Activation

Use when ordered, received and invoiced values disagree. Exclude executing payments or changing supplier bank details.

## Preparation

Prepare the task context with `./arexon command command-reconcile-invoice-exceptions "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify exact invoice, order terms, receipts and prior credits from authorized records. Preserve currency and period while minimizing sensitive payment details.

2. Compare quantities and unit prices independently, including partial receipts and duplicate identifiers. Separate arithmetic exceptions from contractual or tax treatment requiring current qualified evidence.

3. Reconcile matched and disputed totals and assign the next review responsibility. Return a bounded exception record rather than a payment instruction or assumption that a duplicate number proves fraud.

## Acceptance

- Totals and exceptions reconcile to actual terms and receipts.
- Unresolved tax and approval needs remain explicit; no payment is executed.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
