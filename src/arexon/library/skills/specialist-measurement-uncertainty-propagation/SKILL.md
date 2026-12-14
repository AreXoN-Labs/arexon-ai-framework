---
name: specialist-measurement-uncertainty-propagation
description: "Propagate measurement uncertainty with dependence and model limits explicit."
license: MIT
---

# Propagate measurement uncertainty with dependence and model limits explicit.

## Activation

Use when derived quantities require an uncertainty budget. Do not use for treating instrument resolution or repeated-sample variation as the complete error model. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify measured inputs, calibration information and the derived relationship. Separate random variation, shared systematic components and unknown bias before assigning distributions or intervals.

2. Track dependence between inputs rather than assuming independent errors automatically. Use an available analytic or numerical propagation method appropriate to nonlinearity and the quantity's valid domain.

3. Compare a small controlled case with a hand-derived result and inspect sensitivity near singular or bounded transformations. A symmetric input interval need not produce a symmetric output interval.

4. Report the uncertainty measure, coverage assumptions and dominant contributors with the final quantity. Preserve unquantified components explicitly; a precise numerical interval cannot compensate for missing calibration evidence or an invalid measurement model.

## Acceptance

- Reported uncertainty follows the stated dependence and propagation model.
- Unknown bias and unsupported coverage claims remain visible.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
