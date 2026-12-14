---
name: workflow-model-calibration-decision
description: "Evaluate and decide on model recalibration without contaminating held-out quality evidence."
license: MIT
---

# Model Calibration Decision

## Activation

Use when probability reliability affects a bounded model decision. Exclude optimizing thresholds on final labels or giving unqualified high-stakes recommendations.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Freeze candidate identity, intended population, decision costs, and independent evaluation boundaries. Separate discrimination, calibration, prevalence, and actual operational utility.

2. Diagnose reliability across meaningful slices with uncertainty and sparse-region limits. If calibration is already adequate, retain the model rather than fitting an unnecessary transformation.

3. Fit any approved recalibration only on permitted development data and evaluate once on the frozen holdout. Compare thresholds using explicit costs and preserve performance tradeoffs.

4. Obtain independent review of data separation, metrics, and interpretation. Require current primary evidence and qualified review for consequential medical or financial decision assumptions.

5. Return the calibrated artifact identity if created, decision rationale, and failure analysis. Keep deployment, live threshold changes, and population transfer unqualified unless actually authorized and observed.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- Recalibration and threshold decisions preserve evaluation independence.

- The recommendation reflects probability quality, decision costs, and bounded population evidence.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
