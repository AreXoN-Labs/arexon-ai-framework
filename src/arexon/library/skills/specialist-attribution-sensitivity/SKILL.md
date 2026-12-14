---
name: specialist-attribution-sensitivity
description: "Assess how analytical attribution changes under explicit identity and allocation assumptions."
license: MIT
---

# Attribution Sensitivity

## Activation
- Use when an outcome is allocated across multiple recorded touchpoints or sources.
- Do not use for claiming causal channel effectiveness from descriptive allocation.

## Procedure
1. Define the outcome, eligible touchpoint window and identity linkage before choosing an attribution rule. Record which interactions can actually be observed; missing devices or channels should not be treated as proof of no contact.
2. Implement the requested allocation rule with weights that reconcile to the eligible outcome total. Handle repeated touchpoints, ties, missing identifiers and outcomes with no eligible contact explicitly rather than dropping inconvenient rows.
3. Compare a small set of justified alternative assumptions using the same population. Vary lookback, identity coverage or tie handling one at a time, and separate genuine sensitivity from query defects or changed denominators.
4. Present allocation differences with the affected record counts and coverage. State that descriptive attribution is not a causal estimate without additional evidence. If identity matching or instrumentation changed during the period, qualify comparisons rather than presenting one precise ranking as settled truth.

## Acceptance
- Allocated weights reconcile to eligible outcomes, including unattributed and tied cases.
- Sensitivity results preserve the same population and identify which assumption changed each allocation.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
