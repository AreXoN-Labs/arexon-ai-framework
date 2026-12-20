---
name: specialist-model-drift-detection
description: "Distinguish input, prediction and labeled performance drift before selecting a response."
license: MIT
---

# Model Drift Detection

## Activation
- Use when a deployed or replayed model population may have changed.
- Do not use for automatically retraining after any statistical difference.

## Procedure
1. Define reference population, monitoring window and feature/model versions. Input distribution, prediction distribution and observed task loss are separate signals and need not change together.
2. Check instrumentation, missingness and sampling before selecting statistics. Compare meaningful slices and seasonality rather than searching thousands of fields for favorable small p-values.
3. Use delayed ground truth to assess actual quality when available. Preserve unlabeled coverage and consider censoring or feedback loops; a new input category may require a data repair rather than retraining.
4. Set review and response criteria against a stable baseline. Exercise changed and unchanged fixtures. Detection alone is not a causal explanation, and a replacement model still needs independent evaluation before promotion.

## Acceptance
- Input and prediction drift remain distinct from labeled quality changes.
- Control fixtures exercise alerts while missing labels and response decisions stay explicit.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
