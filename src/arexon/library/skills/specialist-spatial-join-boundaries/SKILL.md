---
name: specialist-spatial-join-boundaries
description: "Define spatial joins through explicit boundary and overlap rules."
license: MIT
---

# Define spatial joins through explicit boundary and overlap rules.

## Activation

Use when point or polygon records must be assigned through a spatial join. Do not use for assuming every point belongs to exactly one polygon without checking boundaries. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Confirm aligned coordinate reference systems and the desired spatial predicate. Contains, covers and intersects can produce different answers for points on an edge or shared boundary.

2. Define how overlapping features, holes and unmatched records should be handled before joining. Preserve identifiers so one-to-many matches do not silently multiply aggregate counts.

3. Use the available spatial implementation and build fixtures for an interior point, edge point, hole and overlapping region. Check indexing as an optimization rather than changing the predicate to make a faster query pass.

4. Reconcile input IDs with matched, unmatched and multi-match outcomes. Report ambiguous assignment explicitly and apply tie-breaking only when the domain has authorized a deterministic policy.

## Acceptance

- Boundary fixtures match the stated predicate and assignment policy.
- Unmatched and multiple matches remain visible without silent record loss or duplication.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
