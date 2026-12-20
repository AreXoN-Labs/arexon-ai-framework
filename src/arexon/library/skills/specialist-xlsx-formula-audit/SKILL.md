---
name: specialist-xlsx-formula-audit
description: "Audit spreadsheet formulas and cached results separately."
license: MIT
---

# Audit spreadsheet formulas and cached results separately.

## Activation

Use when an XLSX workbook requires formula correctness or reconciliation. Do not use for treating a library's cached cell values as a fresh calculation. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inventory input cells, formula ranges, named references and supported calculation engine. Identify external links, volatile functions and array formulas before changing individual expressions.

2. Trace representative outputs back through precedents and verify relative versus absolute references. Check copied boundary rows and totals independently so a plausible aggregate cannot conceal a shifted range.

3. Use an available compatible calculation engine to recalculate when authorized. Preserve formulas alongside observed results; if recalculation is unavailable, state that cached values may be stale.

4. Compare edge cases such as blank, zero, text and error cells against an independent small calculation. Do not substitute displayed rounded values for full-precision values in reconciliation.

## Acceptance

- Formula ranges and dependencies implement the stated calculation.
- Freshly calculated results and stored caches are explicitly distinguished.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
