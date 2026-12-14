---
name: specialist-nonlinear-solver-diagnostics
description: "Distinguish nonlinear solver termination from a verified solution."
license: MIT
---

# Distinguish nonlinear solver termination from a verified solution.

## Activation

Use when a nonlinear root or equilibrium calculation reports convergence or failure. Do not use for accepting a solver success flag without checking residuals and domain constraints. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Define the actual residual equations, variable bounds and units. Inspect scaling so one large-magnitude equation cannot dominate a meaningful small constraint unintentionally.

2. Use the available solver and record initial conditions, stopping rule and iteration limit. Keep a reproducible failure case rather than increasing limits indefinitely after repeated stagnation.

3. Check the final residual independently and evaluate whether the candidate lies in the valid domain. Compare multiple justified starting points where different roots or local failure modes matter.

4. Report termination reason, residual norm and sensitivity near the candidate. A small step can indicate stagnation rather than a root, while a small residual may still correspond to an ill-conditioned solution.

## Acceptance

- Accepted candidates satisfy independent residual and domain checks.
- Non-convergence, alternate roots and conditioning uncertainty remain visible.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
