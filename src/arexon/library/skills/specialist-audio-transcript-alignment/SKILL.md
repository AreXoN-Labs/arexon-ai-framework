---
name: specialist-audio-transcript-alignment
description: "Align transcript passages with observable audio timing."
license: MIT
---

# Align transcript passages with observable audio timing.

## Activation

Use when a supplied recording and transcript need synchronized segments. Do not use for inventing unheard speech or identifying a speaker without adequate evidence. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the recording time origin, sample rate and transcript segmentation. Distinguish recording time from wall-clock timestamps and account for any known lead-in or edited sections.

2. Use available approved playback or alignment tools to check segment starts and ends. Mark overlapping speech, silence and unintelligible audio instead of forcing every word into a precise-looking interval.

3. Compare an early, middle and late segment for accumulated drift. If one constant offset does not fit, investigate cuts or rate mismatch before stretching all timestamps proportionally.

4. Deliver corrected segment boundaries with uncertain passages preserved. Report whether alignment was manually observed, tool-generated or independently checked, and avoid treating timing confidence as proof of verbatim transcription.

## Acceptance

- Sampled segments track the same recording without unexplained cumulative drift.
- Unheard or overlapping speech remains explicitly uncertain.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
