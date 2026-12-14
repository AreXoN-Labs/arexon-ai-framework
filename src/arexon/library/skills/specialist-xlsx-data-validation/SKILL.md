---
name: specialist-xlsx-data-validation
description: "Align spreadsheet input validation with workbook rules."
license: MIT
---

# Align spreadsheet input validation with workbook rules.

## Activation

Use when an XLSX requires controlled user-entry ranges or dropdowns. Do not use for assuming validation prevents every pasted or programmatic invalid value. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify editable cells and the domain rule for each range. Distinguish required input, allowed blank values and formulas that must not be overwritten by ordinary entry.

2. Configure validation through available tooling and inspect relative references in custom formulas. Ensure list sources and named ranges remain valid when rows are inserted or sheets are renamed.

3. Exercise boundary entries, pasted invalid values and values entered outside the intended range using an available consumer. Preserve a separate detection path for existing invalid records because prompts alone are not enforcement.

4. Verify protection and editability only where requested, without treating workbook protection as access control or encryption. Deliver validation scope and known bypass or compatibility limits with the candidate workbook.

## Acceptance

- Input rules apply to the intended cells and preserve legitimate blanks or zeros.
- Existing invalid values and unsupported enforcement paths remain visible.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
