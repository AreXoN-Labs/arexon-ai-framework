---
name: specialist-responsive-media
description: "Deliver responsive images without layout instability. Use when web pages choose image sources, intrinsic sizes or responsive media behavior."
license: MIT
---

# Deliver responsive images without layout instability

## Activation

Use when web pages choose image sources, intrinsic sizes or responsive media behavior. Do not use for compressing assets blindly or changing visual content outside the requested interface.

## Procedure

1. Identify the displayed slot size and aspect-ratio contract before creating source variants. Keep source pixel dimensions distinct from CSS layout dimensions and device pixel ratio.

2. Align srcset, sizes and picture alternatives with actual breakpoints and art-direction needs. Avoid downloading an oversized default when a smaller candidate matches the rendered slot.

3. Reserve layout space using valid intrinsic dimensions or the existing aspect-ratio mechanism. Preserve useful alternative text and avoid lazy-loading an important initial-view image without measuring the effect.

4. Exercise narrow, wide and high-density views with browser resource inspection where available. Confirm the selected resource and layout movement rather than assuming multiple source files imply correct delivery.

## Variant and failure path

Art direction can change image proportions, not merely resolution. Match the reserved ratio to the selected source or a stable container so switching variants does not shift adjacent content unexpectedly.

## Acceptance

- Resource selection matches the intended slot under supported breakpoints and densities.
- Image load and failure states preserve layout, readable alternatives and intended content access.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
