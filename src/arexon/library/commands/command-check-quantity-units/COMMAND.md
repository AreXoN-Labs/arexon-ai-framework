---
name: command-check-quantity-units
description: "Check units and magnitude in a quantitative argument."
license: MIT
---

# Check units and magnitude in a quantitative argument.

## Activation

Use when a calculation may mix rates, totals or incompatible units. Exclude claiming empirical correctness solely from dimensional consistency.

## Preparation

Prepare the task context with `./arexon command command-check-quantity-units "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. List quantities, units, reference frames and whether values are absolute or relative. Separate per-unit measures from aggregate stocks and flows.

2. Trace conversions and equations including offsets, powers and denominator changes. Preserve unknown quantities instead of inventing a plausible numeric input.

3. Check limiting cases and rough independent magnitude. Return a reproducible correction or an explicit unresolved relationship, with the model validity remaining a separate question.

## Acceptance

- Equations and conversions have compatible explicit units.
- Magnitude checks accompany honest limits on empirical accuracy.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
