---
name: specialist-css-layout
description: "Resolve CSS sizing and overflow from layout rules. Use when web layouts break under flex, grid, intrinsic sizing or constrained containers."
license: MIT
---

# Resolve CSS sizing and overflow from layout rules

## Activation

Use when web layouts break under flex, grid, intrinsic sizing or constrained containers. Do not use for changing brand direction or component behavior without a visual layout request.

## Procedure

1. Identify the formatting context, containing block and intrinsic size of the element that first overflows. Inspect the nearest constraint rather than adding global overflow clipping to hide the symptom.

2. Check flex or grid minimum-size behavior and the tracks actually available. Use a zero minimum where shrinking is intended, preserving content access when wrapping or scrolling is the correct interaction.

3. Test long unbroken content, translated labels and narrow containers. Keep logical sizing and spacing where writing direction or orientation can affect the layout.

4. Validate the affected states in the project browser tools when available. Compare focus visibility and scroll access as well as screenshots so a visually contained box does not conceal unreachable content.

## Variant and failure path

A child min-width:auto can prevent a flex row from shrinking even when a sibling appears flexible. Inspect that child minimum before changing parent width or suppressing all horizontal overflow.

## Acceptance

- Supported viewport and content variants remain readable without lost controls or clipped focus.
- The fix addresses a named sizing constraint and preserves intended scrolling and wrapping.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
