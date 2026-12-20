---
name: specialist-dimensional-aggregation
description: "Prevent incorrect aggregation when facts join changing dimensions or mixed grains."
license: MIT
---

# Dimensional Aggregation

## Activation
- Use when a report combines fact tables and dimensions at different granularities.
- Do not use for a single-table sum with no grain or relationship ambiguity.

## Procedure
1. State the grain and candidate key of every input before joining. Identify one-to-many and many-to-many relationships, slowly changing dimension versions and measures that are not additive across all dimensions.
2. Test join cardinality using keyed counts and representative duplicate relationships. Decide how historical facts resolve dimension versions and how unmatched keys are represented; a late-arriving dimension must not silently erase the corresponding fact.
3. Aggregate at the appropriate grain before combining measures where necessary. Keep distinct counts, balances, ratios and weighted averages under their own semantics instead of summing a pre-aggregated number indiscriminately.
4. Reconcile totals against independent source quantities and exercise a duplicated dimension row, an overlapping effective-date range and an unmatched key. Report intentional allocation rules and unresolved relationship ambiguity. Do not conceal a grain defect using a broad DISTINCT that changes valid repeated facts.

## Acceptance
- Fixtures with duplicate or changing dimension rows do not inflate or erase valid facts.
- Totals and non-additive measures match independently calculated grain-aware expectations.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
