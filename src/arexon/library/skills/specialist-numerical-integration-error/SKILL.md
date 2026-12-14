---
name: specialist-numerical-integration-error
description: "Estimate integration error against singularities and interval structure."
license: MIT
---

# Estimate integration error against singularities and interval structure.

## Activation

Use when a numerical integral needs accuracy or convergence assessment. Do not use for treating a returned error estimate as proof for every discontinuous integrand. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect the integrand domain, finite or infinite limits and known discontinuities. Separate an improper integral's existence from whether an available quadrature routine returns a number.

2. Split the interval at meaningful singular or discontinuous points where the existing method supports that treatment. Avoid evaluating undefined endpoints merely to satisfy a uniform sampling grid.

3. Compare refinements or independent formulations with the same target quantity. Include a difficult local feature that sparse sampling could miss, and account for cancellation across positive and negative contributions.

4. Report observed convergence, evaluation cost and the estimator's assumptions. If methods disagree or the integral is not known to exist, preserve that uncertainty rather than choosing the most convenient numeric output.

## Acceptance

- Refinement and reference checks support the requested accuracy on the defined domain.
- Singular, unresolved or divergent behavior remains explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
