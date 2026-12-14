---
name: specialist-frontend-internationalization
description: "Keep translated interfaces correct beyond string replacement. Use when frontend interfaces add locales, plural rules or locale-sensitive formatting."
license: MIT
---

# Keep translated interfaces correct beyond string replacement

## Activation

Use when frontend interfaces add locales, plural rules or locale-sensitive formatting. Do not use for changing source terminology or translating user data without a product requirement.

## Procedure

1. Identify translation keys, interpolation values and locale selection ownership. Keep complete messages together so translators can reorder phrases rather than assembling sentences from English-shaped fragments.

2. Use the project locale-aware plural and formatting facilities. Distinguish display formatting from serialized values sent to APIs, especially for decimal separators, dates and currency identifiers.

3. Check layout for expansion and right-to-left direction using logical properties where supported. Preserve user input when locale changes instead of reparsing already formatted text under a new locale blindly.

4. Exercise zero, one and several values, missing keys and a longer translation. Verify fallback behavior and accessible labels through rendered components rather than checking translation-file completeness alone.

## Variant and failure path

A currency symbol is not a unique currency identifier, and formatted dates may be ambiguous across locales. Keep canonical values in state and format only at the presentation boundary before showing or editing them.

## Acceptance

- Rendered messages follow locale plural and interpolation rules without fragment-order assumptions.
- Locale changes preserve canonical values, readable layout and an explicit missing-translation fallback.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
