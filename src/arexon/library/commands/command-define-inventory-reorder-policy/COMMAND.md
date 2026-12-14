---
name: command-define-inventory-reorder-policy
description: "Define a reorder proposal for the actual stock and demand pattern."
license: MIT
---

# Define a reorder proposal for the actual stock and demand pattern.

## Activation

Use when operational inventory needs a transparent replenishment rule. Exclude placing purchases or applying one formula universally.

## Preparation

Prepare the task context with `./arexon command command-define-inventory-reorder-policy "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Define item units, usable stock, reservations and open orders. Inspect shelf life and unreliable inventory observations before calculating availability.

2. Choose a replenishment approach consistent with observed demand and lead-time variability. Include order minimums, service needs and storage constraints rather than using average demand alone.

3. Test late delivery, demand spikes and slow-moving cases. Produce monitoring and recalibration triggers with owners, preserving missing observations as limits on the recommendation.

## Acceptance

- The policy uses explicit stock measures and uncertainty assumptions.
- Scenario checks expose shortage, excess and obsolescence risks.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
