---
name: specialist-experiment-randomization-checks
description: "Validate assignment and exposure integrity before interpreting an experiment outcome."
license: MIT
---

# Experiment Randomization Checks

## Activation
- Use when an A/B experiment has randomized assignment and recorded exposure.
- Do not use for an observational comparison presented without randomization.

## Procedure
1. Identify the randomization unit, allocation rule and eligibility window. Determine whether assignment persists across devices or sessions and whether interference between units could violate the intended comparison.
2. Reconcile assigned, exposed and analyzed populations. Inspect missing assignments, duplicate exposures, cross-variant contamination and allocation imbalance using the prespecified analysis plan; a balanced final outcome table alone does not establish correct randomization.
3. Test assignment determinism or persistence with synthetic identities, including eligibility changes and repeated visits. Trace exclusions applied after assignment and distinguish instrumentation loss from a genuine absence of activity.
4. Report integrity checks before estimating treatment effects. If exposure or sample-ratio anomalies undermine interpretation, mark affected results inconclusive and preserve the original assignment data. Do not repeatedly filter the sample until an expected ratio or favorable result appears.

## Acceptance
- Repeated eligible identities retain the declared assignment and exposure semantics.
- Assigned/exposed/analyzed counts reconcile, with contamination and missingness reported rather than silently removed.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
