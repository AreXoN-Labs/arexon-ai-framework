---
name: specialist-ios-accessibility
description: "Make iOS interactions work with assistive navigation. Use when iOS interfaces change accessibility labels, grouping, actions or dynamic text behavior."
license: MIT
---

# Make iOS interactions work with assistive navigation

## Activation

Use when iOS interfaces change accessibility labels, grouping, actions or dynamic text behavior. Do not use for declaring accessibility compliance from labels or screenshots alone.

## Procedure

1. Identify the actual interactive controls and the meaningful reading order. Preserve native accessibility behavior before adding custom labels, traits or combined elements that may hide separate actions.

2. Describe purpose and current state without repeating the control type unnecessarily. Expose custom actions only when users can discover and operate the same underlying function through the supported interaction.

3. Check large text, layout expansion and focus after state changes. Avoid fixed dimensions that clip essential text and ensure error or completion updates are announced through the appropriate platform mechanism.

4. Exercise available accessibility inspection and assistive navigation on the supported device or simulator. Record which interactions were actually performed rather than inferring screen-reader usability from source attributes.

## Variant and failure path

Combining a row into one accessibility element can hide a secondary button. Test each required action in the assistive navigation order and choose grouping based on independent action ownership, not visual proximity alone.

## Acceptance

- Required actions and current states remain discoverable through the qualified accessibility path.
- Large-text and focus-transition checks preserve content and expose any untested device or assistive mode.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
