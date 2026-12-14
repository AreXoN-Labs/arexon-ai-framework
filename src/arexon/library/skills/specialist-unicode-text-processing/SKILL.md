---
name: specialist-unicode-text-processing
description: "Preserve Unicode meaning across text operations. Use when software slices, compares, normalizes or streams user-visible Unicode text."
license: MIT
---

# Preserve Unicode meaning across text operations

## Activation

Use when software slices, compares, normalizes or streams user-visible Unicode text. Do not use for changing identifiers or stored content normalization without a defined compatibility requirement.

## Procedure

1. Identify whether the operation addresses bytes, code points or user-perceived grapheme clusters. Choose the unit according to the caller contract before changing indexing or length checks.

2. Decode at a clear byte boundary and handle split multibyte sequences incrementally when streaming. Distinguish incomplete input from an intentionally empty string rather than substituting replacement characters silently.

3. Normalize only where the domain defines equivalent forms, and preserve original text when exact reproduction matters. Do not assume case folding or normalization preserves identifier uniqueness automatically.

4. Exercise combining marks, emoji sequences, non-Latin text and malformed byte input. Check round trips and boundary lengths rather than relying on ASCII fixtures to represent all text behavior.

## Variant and failure path

A visible character can span multiple code points and bytes. A display truncation operation must avoid breaking that unit, while a protocol byte limit must still enforce the actual encoded size.

## Acceptance

- Tests use the correct unit for each length, slice and comparison contract.
- Streaming and malformed-input cases cannot silently corrupt exact text or confuse incomplete input with completion.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
