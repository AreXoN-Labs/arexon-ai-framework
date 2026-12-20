---
name: specialist-video-timecode-conform
description: "Conform video edits using explicit time bases and frame identity."
license: MIT
---

# Conform video edits using explicit time bases and frame identity.

## Activation

Use when video segments need accurate timing, cuts or timecode conversion. Do not use for equating frame numbers across variable-rate sources without a mapping. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify source time base, frame-rate mode and requested edit units. Distinguish presentation timestamps, frame indices and displayed timecode, including any drop-frame convention.

2. Build the intended cut map against actual decodable boundaries using available approved tools. Account for leading timestamps and audio offset rather than assuming every clip begins at zero.

3. Export a separate candidate while preserving the agreed cadence and synchronization. A stream copy may cut only at suitable coded boundaries; report when exact cuts require supported re-encoding.

4. Inspect transitions, first and last included frames and an audio synchronization sample. Compare observed duration with the requested interval without hiding rounding to the chosen time base.

## Acceptance

- Cut boundaries and synchronization match the declared timing contract.
- Variable-rate mappings and re-encoding limitations remain visible.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
