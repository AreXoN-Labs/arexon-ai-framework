---
name: specialist-geospatial-crs-alignment
description: "Align geospatial coordinates using declared reference systems."
license: MIT
---

# Align geospatial coordinates using declared reference systems.

## Activation

Use when spatial layers must be compared or transformed between coordinate systems. Do not use for guessing a CRS from coordinate magnitudes or assigning one as a substitute for transformation. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify each layer's actual CRS, axis order and coordinate units from attributable metadata. Distinguish missing reference information from a known but different projection before combining geometries.

2. Use an available approved transformation path and record relevant datum or grid requirements. If the required transformation resource is absent, do not silently accept a lower-assurance fallback as equivalent.

3. Check representative locations, bounds and distances after transformation. Geographic longitude/latitude coordinates do not behave like planar metres for area, buffering or nearest-neighbor calculations.

4. Preserve an original layer and report the exact transformation and remaining positional uncertainty. Include antimeridian or projection-edge behavior when the data crosses those boundaries rather than checking only a central point.

## Acceptance

- Transformed layers align under a declared axis and unit convention.
- Missing datum resources and positional uncertainty remain visible.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
