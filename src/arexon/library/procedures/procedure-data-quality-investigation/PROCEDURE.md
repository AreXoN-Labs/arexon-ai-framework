---
name: procedure-data-quality-investigation
description: "Trace a data discrepancy to a reproducible population. Use when supplied data totals disagree or missing and duplicated records may alter results."
license: MIT
---

# Trace a data discrepancy to a reproducible population

## Activation

Use when supplied data totals disagree or missing and duplicated records may alter results. Do not repair source data silently or infer a causal explanation from aggregation differences. Blueprint only; current authority still applies.

## Procedure

1. Define the intended unit, time range and population before calculating. Retain the supplied input identity and specify what constitutes a duplicate, revision or genuinely separate observation.

2. Count missing fields, invalid values and conflicting versions independently. Decide deduplication order before exclusions so an older valid value cannot silently replace a missing latest observation.

3. Implement a reproducible transformation with explicit exclusion counts and denominators. Preserve zero observations separately from missing values and distinguish zero total weight from a valid zero metric.

4. Cross-check totals through an independent calculation and exercise a malformed or boundary case. Compare alternative plausible handling rules only as labeled sensitivity analysis.

5. Return the corrected calculation and a traceable discrepancy explanation. Separate an actual input defect from a policy choice that requires a product decision.

## Acceptance

- Reported totals can be reconstructed from source IDs and explicit inclusion rules.
- Independent arithmetic agrees and no missing value is silently imputed as an observed zero.

Keep phase inputs, artifact IDs and observed outcomes in the existing task record. Block only dependent work.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; execution and qualification remain separate.
