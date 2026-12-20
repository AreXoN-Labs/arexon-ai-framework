---
name: specialist-notebook-state-audit
description: "Audit notebooks for hidden execution-state dependencies."
license: MIT
---

# Audit notebooks for hidden execution-state dependencies.

## Activation

Use when a computational notebook needs reproducible results or safe review. Do not use for executing untrusted cells or treating saved outputs as fresh observations. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect cell order, execution counts and external inputs before running anything. Identify operations with filesystem, network or credential effects and keep execution within the approved task scope.

2. Trace variables and imports that may depend on out-of-order execution. A cell can display a plausible saved result while its current source no longer produces that value.

3. When execution is authorized and dependencies already exist, restart from a clean kernel and run the intended sequence. Preserve failure location and input identity instead of skipping a failing cell to complete the remaining display.

4. Compare outputs that matter for the conclusion, including generated artifacts and randomness. Report source inspection, saved-output inspection and actual clean execution separately, with unsupported dependencies left unexecuted rather than installed automatically.

## Acceptance

- Required results do not depend on unexplained hidden kernel state.
- Saved outputs and newly observed execution evidence remain distinct.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
