---
name: specialist-model-fairness-slices
description: "Evaluate error differences across permitted population slices with uncertainty."
license: MIT
---

# Model Fairness Slices

## Activation
- Use when defined population groups face materially different model harms.
- Do not use for new sensitive-attribute collection or legal-compliance certification.

## Procedure
1. Identify the decision, harm and already permitted population attributes. Choose slices from the actual risk and avoid unnecessary disclosure of small or identifiable groups.
2. Measure relevant error quantities and denominators on held-out outcomes. Keep prevalence, calibration and threshold effects separate; one parity measure does not establish all forms of fairness.
3. Inspect label quality and missing group membership. Report unavailable or uncertain estimates for sparse groups instead of merging them silently into the majority.
4. Evaluate proposed mitigation on the same population and decision rule, including effects on previously well-served groups. Preserve overall task requirements and expose tradeoffs. Technical metrics inform review but cannot certify universally fair or lawful deployment.

## Acceptance
- Slice results expose denominators, uncertainty and unavailable group membership.
- Mitigation comparisons preserve held-out scope and report cross-group tradeoffs.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
