---
name: specialist-semantic-metric-contracts
description: "Define a reproducible metric contract with stable population, grain and denominator."
license: MIT
---

# Semantic Metric Contracts

## Activation
- Use when multiple reports or services disagree about the same named metric.
- Do not use for choosing business goals without a measurable dataset.

## Procedure
1. Write the metric as a population, observation grain, time boundary and aggregation. Name the numerator, denominator, units and exclusions explicitly; a familiar label such as active user is not an executable definition.
2. Trace the fields to their actual dataset versions and joins. Check whether slowly changing dimensions, deleted entities or late events alter historical membership, and state whether published periods are frozen or restated.
3. Build a small hand-checkable example with duplicates, missing values, boundary timestamps and entities that qualify through different paths. Derive the expected result independently of the production query rather than copying its output into a golden fixture.
4. Compare the contract against existing consumers and propose a versioned transition for incompatible meanings. Publish the formula and coverage limits with the value. Do not repair disagreement by silently changing a denominator that another consumer still relies on.

## Acceptance
- A small independently calculated fixture matches the implemented numerator, denominator and unit.
- Each consumer can identify the metric version and whether historical periods may be restated.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
