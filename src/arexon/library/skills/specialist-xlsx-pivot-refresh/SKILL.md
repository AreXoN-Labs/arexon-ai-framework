---
name: specialist-xlsx-pivot-refresh
description: "Verify pivot tables against their source and refresh state."
license: MIT
---

# Verify pivot tables against their source and refresh state.

## Activation

Use when a workbook pivot must reflect a changed dataset. Do not use for assuming saved pivot output refreshes itself when source cells change. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the pivot source, cache and requested grouping. Check whether the source is a fixed range, named table or external connection before extending data or editing output cells.

2. Reconcile source row counts and distinct key samples with the pivot assumptions. Inspect filters, calculated fields and date grouping so excluded records are not mistaken for absent data.

3. Refresh through an available compatible consumer only when the source access is authorized. Do not silently activate external connections or embedded macros to obtain apparently current results.

4. Compare totals and one sparse category with an independent aggregation. Record refresh time and engine where observed; otherwise label saved pivot output as potentially stale rather than declaring current completeness.

## Acceptance

- Pivot totals and filters reconcile with the declared source snapshot.
- External refresh and stale-cache limits remain explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
