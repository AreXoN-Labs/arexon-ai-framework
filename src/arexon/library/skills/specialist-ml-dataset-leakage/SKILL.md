---
name: specialist-ml-dataset-leakage
description: "Detect model evaluation leakage through shared entities, target information and fitted preprocessing."
license: MIT
---

# Ml Dataset Leakage

## Activation
- Use when a model score may include information unavailable during deployment.
- Do not use for ordinary source lineage without a training/evaluation split.

## Procedure
1. Define the prediction moment, target construction and true leakage unit before examining scores. Shared subjects, document families or future-derived fields may cross an otherwise random row split.
2. Compare exact and near-duplicate candidates with bounded synthetic examples. Distinguish legitimate repeated observations from the same entity leaking into both training and evaluation.
3. Fit normalization, imputation and feature selection only on the allowed training population. Audit preprocessing and label-derived aggregates, not merely the estimator's training call.
4. Re-evaluate a corrected split or ablated suspicious feature while holding other conditions fixed. Preserve the held-out population and unresolved leakage channels; never remove only examples where the current model looks unusually strong.

## Acceptance
- Injected shared-entity and future-derived leakage is identified at its actual boundary.
- Corrected evaluation rebuilds preprocessing from permitted training data and retains traceable held-out membership.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
