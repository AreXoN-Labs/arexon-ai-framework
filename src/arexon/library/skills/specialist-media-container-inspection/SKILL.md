---
name: specialist-media-container-inspection
description: "Inspect media streams without inferring codecs from filenames."
license: MIT
---

# Inspect media streams without inferring codecs from filenames.

## Activation

Use when an audio or video file needs compatibility or corruption triage. Do not use for executing an unknown media payload or installing codec packs automatically. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect the actual container and stream inventory with available approved tools. Record codecs, time bases, dimensions, channel layout and duration estimates independently from the filename suffix.

2. Check whether timestamps, stream lengths and advertised metadata agree. A container opening successfully does not prove that every frame or audio packet decodes through the intended end.

3. Use bounded decoding or a supported integrity scan when permitted. Distinguish unsupported codec features from corrupted input, and keep parser failure or incomplete coverage explicit.

4. Prepare a compatibility explanation tied to the actual receiving application. If conversion is proposed, state the expected quality and metadata losses before choosing an available path rather than recommending indiscriminate transcoding.

## Acceptance

- The reported stream properties come from inspected content.
- Incomplete decoding and consumer compatibility remain separately observable.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
