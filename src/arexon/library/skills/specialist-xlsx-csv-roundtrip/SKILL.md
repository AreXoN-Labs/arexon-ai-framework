---
name: specialist-xlsx-csv-roundtrip
description: "Export spreadsheet data to CSV with explicit information loss."
license: MIT
---

# Export spreadsheet data to CSV with explicit information loss.

## Activation

Use when selected XLSX sheets must become interoperable CSV data. Do not use for promising a CSV preserves formulas, styles or multiple worksheets. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Define the target sheet, rectangular data region and whether formulas or evaluated values are required. Separate displayed text from underlying values before choosing the export representation.

2. Specify encoding, delimiter, quoting and newline handling for the receiving system. Preserve leading-zero identifiers and distinguish empty cells from meaningful empty strings where the target format permits it.

3. Export to a separate file with available tools and independently parse it. Check embedded separators, line breaks, non-ASCII text and values that a spreadsheet consumer might interpret as formulas.

4. Reconcile row and column counts plus representative typed values. Document losses such as styles, charts, formulas and workbook relationships; avoid automatically reopening untrusted formula-like values as executable spreadsheet input.

## Acceptance

- The receiving parser recovers the intended rectangular values.
- Workbook-only features and formula-injection risks are not concealed by a successful export.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
