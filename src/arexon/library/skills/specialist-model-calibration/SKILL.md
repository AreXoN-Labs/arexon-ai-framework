---
name: specialist-model-calibration
description: "Evaluate whether predicted probabilities match observed frequencies in the intended population."
license: MIT
---

# Model Calibration

## Activation
- Use when probabilities drive thresholds or expected-outcome decisions.
- Do not use for outputs that are arbitrary scores with no probability interpretation.

## Procedure
1. Define the predicted event and deployment population. Check whether sampling, class weighting or a shifted base rate changes the probability interpretation expected by consumers.
2. Evaluate held-out probabilities with a proper scoring measure and a reliability view. Report counts and uncertainty for sparse score ranges rather than trusting a smooth curve.
3. Fit any calibration transformation on a separate allowed calibration set. Keep discrimination and calibration metrics distinct so improvement in one cannot conceal deterioration in the other.
4. Inspect relevant groups, periods and threshold boundaries, including missing predictions. Version the mapping and report unsupported tails; historical calibration does not establish permanent validity after a model or population change.

## Acceptance
- Calibration and discrimination are reported separately on untouched examples.
- A fitted mapping is independently checked on sparse ranges and decision thresholds.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
