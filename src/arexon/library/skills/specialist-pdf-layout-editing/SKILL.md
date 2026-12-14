---
name: specialist-pdf-layout-editing
description: "Edit PDF layout without concealing reflow or rendering damage."
license: MIT
---

# Edit PDF layout without concealing reflow or rendering damage.

## Activation

Use when an existing PDF needs a bounded visual correction. Do not use for rewriting the source manuscript or claiming PDF editing preserves semantic structure automatically. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify whether the requested change affects page boxes, text placement, annotations or underlying source content. Prefer editing an available authoritative source when it can reproduce the intended document.

2. Inspect font availability, text encoding and object positioning before replacement. A visible word can consist of positioned glyphs rather than a normal editable paragraph.

3. Keep an untouched input and produce a separate candidate. Render affected pages through an available approved renderer; compare clipped text, line breaks and neighboring graphics at useful magnification.

4. Check extraction and page dimensions as well as appearance. If layout can only be verified visually, state that tags, searchability and accessibility were not established by that observation.

## Acceptance

- Affected pages preserve readable text and intended geometry.
- Unverified semantic or accessibility properties remain explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
