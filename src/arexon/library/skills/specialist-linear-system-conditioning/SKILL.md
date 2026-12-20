---
name: specialist-linear-system-conditioning
description: "Assess linear solutions through residuals and conditioning."
license: MIT
---

# Assess linear solutions through residuals and conditioning.

## Activation

Use when a linear solve or least-squares result appears unstable or implausible. Do not use for forming an explicit inverse solely to solve a standard linear system. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect matrix shape, rank assumptions and scaling of rows and columns. Distinguish an inconsistent system from an underdetermined one before selecting an available factorization.

2. Use the existing numerical library's appropriate solve or least-squares path. Keep pivoting and rank thresholds attributable rather than silently replacing a singular problem with an arbitrary answer.

3. Compute the residual using the original matrix and right-hand side. Perturb inputs within a meaningful bound to reveal whether a small residual conceals large solution sensitivity.

4. Compare an analytically controlled or independently solved case where available. Report rank, conditioning indicators and the solution convention, including minimum-norm behavior if that is what the chosen method provides.

## Acceptance

- The returned vector satisfies the stated residual and solution convention.
- Sensitivity and rank uncertainty are not concealed by a solver returning successfully.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
