---
name: specialist-audio-loudness-preparation
description: "Prepare audio loudness without confusing peak and program level."
license: MIT
---

# Prepare audio loudness without confusing peak and program level.

## Activation

Use when audio must meet a supplied delivery loudness requirement. Do not use for choosing an arbitrary normalization target or promising inaudible quality from measurements alone. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Read the actual delivery specification and distinguish integrated loudness, true peak and sample peak. Identify mono, stereo or multichannel layout before interpreting measurements.

2. Measure the complete intended program using available approved tools. Keep channel mapping and silence handling consistent, and do not assume one short loud segment represents the whole recording.

3. Apply the smallest permitted gain or dynamics adjustment to a separate candidate. Check clipping, pumping and changed noise audibility; reducing peaks can alter the sound even when a meter reaches its target.

4. Re-measure the final encoded output because lossy encoding can change peaks. Perform a bounded listening check when available and report untested playback or perceptual conditions separately from numerical compliance.

## Acceptance

- The final output meets the supplied measured loudness and peak limits.
- Channel integrity and untested listening quality remain explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
