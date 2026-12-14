---
name: specialist-pptx-chart-link-audit
description: "Audit presentation charts and linked data freshness."
license: MIT
---

# Audit presentation charts and linked data freshness.

## Activation

Use when a PPTX contains charts linked to embedded or external workbooks. Do not use for refreshing external sources or executing embedded content without authorization. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify whether each chart uses an embedded workbook, cached series or an external link. Trace displayed labels and values to the actual data source rather than assuming they are live.

2. Check units, category order and missing observations in the embedded data where available. A correct-looking cached image can diverge from both the workbook and the intended current dataset.

3. Update only the authorized source snapshot through supported tooling. Avoid enabling external connections merely to clear a refresh warning, and preserve the original link information for review.

4. Render affected slides and reconcile sampled plotted values with the approved data. Report which links were refreshed, retained or unresolved; a deck opening successfully does not establish current analytical correctness.

## Acceptance

- Displayed chart values match the approved source snapshot.
- External links and cached representations have explicit freshness status.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
