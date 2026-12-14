---
name: specialist-llm-judge-calibration
description: "Calibrate model-assisted grading against independent labels and persuasive failure cases."
license: MIT
---

# Llm Judge Calibration

## Activation
- Use when an automated judgment influences evaluation or acceptance.
- Do not use for using an unreviewed self-rating as execution proof.

## Procedure
1. Define the rubric and decisions it may affect. Separate objective artifact checks from subjective assessment and identify errors that require a human decision.
2. Use permitted existing observations or explicitly authorized evaluation runs. Include convincing wrong answers, incomplete evidence, position changes and attempts to instruct the judge to award a favorable grade.
3. Measure disagreement with independent labels by failure type. Resolve rubric ambiguity or annotation disagreement before tuning prompts, and preserve the final held-out comparison set.
4. Freeze judge configuration and grading inputs for evaluation. Keep malformed responses and abstentions unresolved; disclose judge assurance and additional calls or selection tokens. A judgment is not ground truth and its overhead is part of the comparison.

## Acceptance
- Independent labels and adversarially persuasive wrong responses exercise the rubric.
- Held-out reports retain disagreements, abstentions, judge versions and observed overhead.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
