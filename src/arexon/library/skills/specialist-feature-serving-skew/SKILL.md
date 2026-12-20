---
name: specialist-feature-serving-skew
description: "Find the first divergent feature value between training and serving paths."
license: MIT
---

# Feature Serving Skew

## Activation
- Use when paired prediction examples disagree despite an expected common feature contract.
- Do not use for broad drift monitoring without paired observations.

## Procedure
1. Select paired examples with entity identity, source timestamps and feature-definition versions. Capture approved metadata or synthetic values when real payloads would disclose sensitive information.
2. Compare preprocessing, category encoding, defaults, precision and order across training and serving. Include lookup acquisition time because freshness differences can explain divergent values even with identical code.
3. Reconstruct bounded inference inputs and compare intermediate values before the model call. Do not silently reorder features or blame the estimator for a schema mismatch.
4. Repair the owning transformation or interface and validate missing, unseen-category and numeric boundaries. Separate paired prediction effects from general offline accuracy, and mark unavailable production observations unverified rather than claiming both paths match.

## Acceptance
- Paired fixtures identify the first transformation or freshness divergence.
- Repaired paths agree on feature order, defaults and representative intermediate values.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
