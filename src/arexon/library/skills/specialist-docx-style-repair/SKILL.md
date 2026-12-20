---
name: specialist-docx-style-repair
description: "Repair Word styles while preserving document semantics."
license: MIT
---

# Repair Word styles while preserving document semantics.

## Activation

Use when a DOCX has inconsistent heading, paragraph or list styling. Do not use for manually restyling every run or changing the author's argument. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inventory named styles, direct formatting and section boundaries. Determine whether the defect comes from inheritance, a style definition or an isolated override before changing global formatting.

2. Modify the smallest appropriate style and preserve numbering definitions. A bold paragraph is not necessarily a semantic heading, and changing its appearance alone does not repair navigation.

3. Check headers, footers, captions and tables that inherit the affected style. Keep intentional local emphasis and avoid converting all paragraphs into one generic body style.

4. Reopen or render using an available supported consumer. Compare heading navigation, list continuation and page breaks as well as font appearance; report layout uncertainty when the target renderer is unavailable.

## Acceptance

- Changed styles yield consistent intended hierarchy and numbering.
- Intentional emphasis and unrelated sections remain intact.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
