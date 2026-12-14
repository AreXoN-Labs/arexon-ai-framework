---
name: specialist-analytical-missingness
description: "Diagnose missing analytical values without disguising unavailable observations as zeros."
license: MIT
---

# Analytical Missingness

## Activation
- Use when missing fields or records could change an analytical conclusion.
- Do not use for general imputation of inputs for a separately specified ML training pipeline.

## Procedure
1. Separate missing records, missing fields, explicit nulls and legitimate zero values. Trace how extraction, joins and validation create each category before assigning a statistical explanation to the pattern.
2. Measure missingness by relevant time, source and population slices. Compare observed distributions where useful, while acknowledging that observed data alone may not establish why unobserved values are absent.
3. Choose exclusion, explicit unknown categories, sensitivity bounds or an imputation method according to the analysis question and justified assumptions. Preserve an indicator of any derived replacement and avoid using future information to fill historical gaps.
4. Recalculate the key result under plausible alternatives and report denominator changes. A tidy complete table is not evidence that uncertainty disappeared. If the missing population could reverse the requested conclusion, narrow the claim or identify the additional observation needed before making the decision.

## Acceptance
- Null, absent and zero fixtures retain distinct meanings throughout the calculation.
- The final result exposes exclusions or imputation and demonstrates sensitivity to material missingness assumptions.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
