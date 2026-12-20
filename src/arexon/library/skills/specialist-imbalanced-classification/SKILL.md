---
name: specialist-imbalanced-classification
description: "Choose and evaluate thresholds for rare outcomes without misleading majority-class accuracy."
license: MIT
---

# Imbalanced Classification

## Activation
- Use when rare positives or asymmetric error costs determine usefulness.
- Do not use for balanced tasks already covered by an appropriate supplied metric.

## Procedure
1. Define the positive event, deployment prevalence and costs of false positives and false negatives. Establish whether the evaluation sample deliberately overrepresents rare examples.
2. Inspect threshold-dependent precision, recall and confusion counts on held-out predictions. Include positive sample size and uncertainty rather than relying on one area-under-curve summary.
3. Choose thresholds using an allowed tuning population and the stated decision rule. Estimate review volume under plausible prevalence separately from actually observed production workload.
4. Test ties, abstentions, missing predictions and a period with no positives. Preserve failed inference in the denominator; if the sample cannot bound the required rare-event error, expose that evidence gap instead of presenting a precise reliable rate.

## Acceptance
- Threshold reports include prevalence, confusion counts and abstained or failed cases.
- The chosen operating point is independently evaluated with visible uncertainty and workload assumptions.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
