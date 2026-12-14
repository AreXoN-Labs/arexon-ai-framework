---
name: specialist-pptx-master-layouts
description: "Repair presentation layouts through the correct master hierarchy."
license: MIT
---

# Repair presentation layouts through the correct master hierarchy.

## Activation

Use when a PPTX has inconsistent placeholders, spacing or inherited styling. Do not use for redesigning the brand or flattening editable slides into images. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the slide, layout and master responsible for each inconsistent element. Distinguish placeholders from free-positioned shapes before editing a shared template.

2. Change the narrowest intended inheritance level and inspect all slides using it. Preserve title and content roles so moving an object does not destroy its semantic relationship or future editability.

3. Check aspect ratio, image cropping and overflow under representative short and long content. Avoid compensating for a master defect with many unrelated per-slide overrides.

4. Render the affected slide families with available tools and compare both visual alignment and editable object structure. Report font substitution or unsupported animations separately from the static layout check.

## Acceptance

- All intended layout consumers receive the correction without unrelated slide changes.
- Text remains readable and placeholders retain their editing roles.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
