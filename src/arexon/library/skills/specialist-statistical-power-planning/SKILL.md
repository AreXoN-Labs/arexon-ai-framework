---
name: specialist-statistical-power-planning
description: "Plan sample size or duration from a declared effect, variability and decision rule."
license: MIT
---

# Statistical Power Planning

## Activation
- Use when a proposed experiment needs a defensible precision or detection plan.
- Do not use for post-hoc justification of an already observed favorable result.

## Procedure
1. Specify the estimand, randomization unit and decision threshold before selecting a formula or simulation. Express the smallest decision-relevant effect in actual units, and distinguish it from an effect guessed solely to make the experiment affordable.
2. Estimate baseline variability and correlation from representative historical data where available. Account for clustering, unequal allocation, rare outcomes or repeated measurements when those properties change the effective information in a sample.
3. Calculate or simulate the design under stated assumptions, including attrition and incomplete exposure. Explore sensitivity to plausible baseline rates and variance; report a range when the inputs are uncertain rather than manufacturing a precise duration.
4. Document stopping, monitoring and multiple-comparison rules with the design. Repeatedly examining results can change error behavior and cannot be treated as a fixed-horizon plan without justification. If the feasible sample cannot answer the question, revise the decision scope rather than promising unsupported certainty.

## Acceptance
- The plan reproduces its sample/duration calculation under pinned assumptions and units.
- Sensitivity, attrition and monitoring rules are visible before outcomes are examined.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
