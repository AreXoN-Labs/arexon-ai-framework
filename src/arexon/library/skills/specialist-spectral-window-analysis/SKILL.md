---
name: specialist-spectral-window-analysis
description: "Interpret finite-window spectra with explicit resolution and scaling."
license: MIT
---

# Interpret finite-window spectra with explicit resolution and scaling.

## Activation

Use when a sampled signal needs a spectrum or spectral comparison. Do not use for reading one Fourier peak as an exact frequency or calibrated power automatically. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Record sample spacing, observation duration and detrending choices. Distinguish frequency-bin spacing from the ability to resolve nearby components under the actual window.

2. Choose an available window and amplitude or power normalization appropriate to the target quantity. Track coherent gain or equivalent bandwidth where required instead of comparing differently scaled spectra directly.

3. Exercise a tone between bins, a transient and two nearby tones using controlled fixtures. Inspect leakage and endpoint discontinuities before interpreting weak peaks as genuine components.

4. Compare results under a justified alternate duration or window without changing the scientific question. Report averaging, one-sided scaling and uncertainty; zero padding changes visual interpolation rather than creating new measured information.

## Acceptance

- Spectral values use a stated normalization and known observation window.
- Leakage, resolution limits and weak-feature uncertainty remain explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
