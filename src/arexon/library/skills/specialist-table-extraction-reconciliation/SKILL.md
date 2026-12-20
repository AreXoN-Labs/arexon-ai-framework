---
name: specialist-table-extraction-reconciliation
description: "Reconcile extracted tables with row, column and source identity."
license: MIT
---

# Reconcile extracted tables with row, column and source identity.

## Activation

Use when tables must be recovered from PDFs, scans or rendered pages. Do not use for treating visually aligned text as an already correct rectangular dataset. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify table boundaries, repeated headers, continuation pages and merged cells in the source. Preserve page and region locators so each reconstructed row can be traced back independently.

2. Use the available extraction path and retain uncertain cells rather than filling them from a plausible pattern. Distinguish a blank measurement from a cell that the parser failed to read.

3. Reconcile row counts, column roles and totals where those checks are meaningful. A matching grand total can conceal offsetting cell errors, so inspect representative numeric and categorical samples as well.

4. Deliver the table with uncertainty markers and a record of manual corrections. Do not claim a schema or unit solely from positional similarity when the source heading remains ambiguous.

## Acceptance

- Reconstructed rows and columns match the verified source structure.
- Uncertain cells and correction provenance survive delivery.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
