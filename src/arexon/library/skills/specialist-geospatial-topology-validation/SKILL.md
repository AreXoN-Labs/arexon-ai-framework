---
name: specialist-geospatial-topology-validation
description: "Validate geometry topology without silently altering the intended features."
license: MIT
---

# Validate geometry topology without silently altering the intended features.

## Activation

Use when polygon or line data needs repair or spatial validity checks. Do not use for assuming a library's automatic repair preserves domain meaning. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect the geometry type, coordinate precision and intended topology. Distinguish self-intersections, duplicate vertices, holes and multipart features because they imply different repair choices.

2. Use available validity diagnostics and locate problematic coordinates or feature IDs. Preserve the original geometry so a repair can be compared rather than replacing evidence of the defect.

3. Evaluate candidate repairs against area, connectivity and feature identity. A valid polygon obtained by splitting or dropping pieces can still misrepresent the original parcel or boundary.

4. Run the intended downstream operation on representative repaired and unchanged features. Report unresolved ambiguous geometry for a domain decision instead of selecting the visually simplest result without justification.

## Acceptance

- Repaired features satisfy validity checks and preserve the agreed spatial meaning.
- Area, connectivity or identity changes are reported explicitly.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
