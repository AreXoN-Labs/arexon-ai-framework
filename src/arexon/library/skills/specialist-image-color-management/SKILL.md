---
name: specialist-image-color-management
description: "Preserve intended image color across profiles and exports."
license: MIT
---

# Preserve intended image color across profiles and exports.

## Activation

Use when images need conversion between color spaces or publication outputs. Do not use for treating an uncalibrated preview as a color-accuracy certificate. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify embedded profiles, target color space and the intended display or print workflow. Distinguish assigning a profile from converting pixel values through a profile-aware transform.

2. Use available approved color-management tooling and keep a separate original. Inspect transparency and bit depth because a conversion can change more than the visible gamut.

3. Check representative saturated colors, neutral areas and gradients for clipping or banding. Soft proofing depends on an actual target profile and should not be invented from a generic monitor appearance.

4. Compare metadata, dimensions and selected pixel behavior after export. Report missing profiles or unqualified display conditions explicitly; a matching filename extension does not establish that the receiver will interpret the colors correctly.

## Acceptance

- Exported profiles and pixel representation match the stated target workflow.
- Gamut and display uncertainty remain distinct from successful file conversion.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
