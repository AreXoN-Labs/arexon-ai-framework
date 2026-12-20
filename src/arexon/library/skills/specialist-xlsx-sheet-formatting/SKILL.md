---
name: specialist-xlsx-sheet-formatting
description: "Format spreadsheets without changing underlying values."
license: MIT
---

# Format spreadsheets without changing underlying values.

## Activation

Use when an XLSX needs readable layout or number formats. Do not use for converting cell contents merely to obtain a preferred display. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Separate raw value, formula and display format for the affected cells. Identify locale-sensitive dates, percentages and identifiers before applying broad column formatting.

2. Change styles and widths at the smallest useful range. Preserve merged-cell semantics, frozen panes and print boundaries where they support the actual user task rather than copying one style across everything.

3. Check that leading zeros, negative amounts and very large values remain interpretable. A rounded display must not be presented as a change in stored numerical precision.

4. Reopen or render representative sheets with an available consumer. Compare raw-value samples before and after the edit, and inspect print pagination separately from on-screen appearance when printing matters.

## Acceptance

- Required cells remain readable with unchanged intended stored values.
- Display rounding, print layout and actual calculation precision are not confused.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
