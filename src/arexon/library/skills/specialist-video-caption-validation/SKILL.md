---
name: specialist-video-caption-validation
description: "Validate caption timing, encoding and readable segmentation."
license: MIT
---

# Validate caption timing, encoding and readable segmentation.

## Activation

Use when a video has captions or subtitles requiring correction. Do not use for claiming accessibility from a syntactically valid subtitle file alone. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the subtitle format, time origin and whether cues are burned in or selectable. Keep caption text tied to the authorized recording rather than completing uncertain speech from context.

2. Check overlapping cues, reversed or zero durations and encoding errors through an available parser. Distinguish intentional simultaneous speakers from an accidental collision in one display region.

3. Review cue lengths and transitions against the actual audio and visible content. Preserve meaningful non-speech information where required without obstructing essential on-screen text.

4. Test representative playback or rendering with an available consumer. Report file-level validation separately from observed synchronization, readability and accessibility; a successful parse does not establish those user outcomes.

## Acceptance

- Cues have valid timing and preserve the intended spoken or meaningful audio content.
- Playback synchronization and unsupported display behaviors are explicitly qualified.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
