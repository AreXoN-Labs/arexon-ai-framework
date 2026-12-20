---
name: specialist-funnel-conversion-analysis
description: "Compute a funnel using explicit event ordering, eligibility and conversion windows."
license: MIT
---

# Funnel Conversion Analysis

## Activation
- Use when a user or entity must complete an ordered sequence of analytical events.
- Do not use for a collection of independent event totals without sequence requirements.

## Procedure
1. Define the entity key, entry event, required steps and permitted time between them. Decide whether repeated entries create separate attempts, whether steps may be skipped and how the analysis handles activity before the first eligible entry.
2. Normalize duplicate and late events without inventing order from ingestion timestamps. Identify ties and out-of-order instrumentation, and separate missing observation from a verified failure to progress.
3. Build example journeys covering repeated attempts, equal timestamps, a timeout and a successful path that crosses a reporting boundary. Calculate expected membership at each stage before implementing the query.
4. Report stage counts, eligible denominators and the observation cutoff together. Compare cohorts with the same window and event definition; an apparent drop can come from instrumentation changes or incomplete recent journeys. Keep causal explanations separate from the observed conversion pattern.

## Acceptance
- Hand-checkable journeys enter each funnel stage under the declared ordering and attempt rules.
- Recent incomplete windows and instrumentation gaps cannot become fabricated drop-off counts.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
