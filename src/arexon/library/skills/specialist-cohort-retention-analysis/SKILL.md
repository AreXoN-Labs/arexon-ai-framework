---
name: specialist-cohort-retention-analysis
description: "Measure cohort retention with explicit eligibility, observation windows and censoring."
license: MIT
---

# Cohort Retention Analysis

## Activation
- Use when retention or repeat activity must be compared across entry cohorts.
- Do not use for a simple total-user trend with no cohort membership.

## Procedure
1. Define cohort entry, qualifying return activity and the entity key before grouping records. Separate an entity's first eligible event from an arbitrary first event in the available extract; truncated history can misclassify returning entities as new.
2. Specify interval boundaries and the denominator for each period. Recent cohorts may not have had enough time to return, so distinguish right-censored observations from observed non-return rather than filling unfinished cells with zero.
3. Deduplicate activity at the declared grain and test reactivation, account merging and late events. Build a tiny timeline where expected cohort membership and return periods can be checked manually.
4. Compare like-for-like observation horizons, and report cohort size and uncertainty alongside rates. Investigate apparent improvements caused by changing acquisition mix or eligibility rules. Avoid interpreting retention differences as causal product effects without an appropriate experimental or identification design.

## Acceptance
- Boundary timelines produce the expected cohort and return-period membership without double counting.
- Unfinished observation periods remain censored or unavailable, with denominators visible.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
