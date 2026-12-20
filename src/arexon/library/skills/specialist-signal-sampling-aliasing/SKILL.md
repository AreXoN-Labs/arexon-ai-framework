---
name: specialist-signal-sampling-aliasing
description: "Diagnose aliasing and sampling-rate assumptions."
license: MIT
---

# Diagnose aliasing and sampling-rate assumptions.

## Activation

Use when sampled signals are resampled or interpreted in the frequency domain. Do not use for assuming a higher output sample rate restores information already lost. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the original sampling rate, acquisition filtering and frequencies relevant to the task. Distinguish uniformly sampled data from irregular timestamps before applying regular-grid signal operations.

2. Construct a known-frequency example to expose spectral folding at the actual sample rate. Consider the anti-alias filter before decimation rather than treating point deletion as neutral compression.

3. Use available approved resampling tools with explicit filter and boundary behavior. Keep time alignment and transient effects visible when comparing resampled and original signals.

4. Check recovered frequency, amplitude and phase on a controlled fixture and inspect a representative real segment. Report unresolved acquisition aliasing separately because later interpolation cannot uniquely reconstruct missing information.

## Acceptance

- Resampling preserves the stated retained band within the tested tolerance.
- Irrecoverable aliasing and boundary transients are not hidden by smoother output.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
