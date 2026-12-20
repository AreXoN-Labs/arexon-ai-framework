---
name: specialist-raster-nodata-resampling
description: "Resample rasters while preserving missing-data and pixel semantics."
license: MIT
---

# Resample rasters while preserving missing-data and pixel semantics.

## Activation

Use when raster grids need reprojection, resolution change or alignment. Do not use for using the same interpolation method for categorical labels and continuous measurements. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify pixel interpretation, CRS, grid origin, resolution and nodata representation. Distinguish a valid zero measurement from missing data before choosing a resampling method.

2. Align target grid boundaries deliberately using available geospatial tools. Select an interpolation appropriate to continuous values or categorical classes and inspect how masks participate in that operation.

3. Check edges, sparse valid regions and values adjacent to nodata. Avoid averaging a sentinel value into valid measurements or creating fractional class labels through an inappropriate interpolation method.

4. Compare control pixels, spatial extent and valid-data counts after conversion. Report changes in effective resolution and missing-data coverage rather than claiming the new grid contains additional measured detail.

## Acceptance

- Valid values and categorical identities retain the intended resampling meaning.
- Nodata propagation and grid alignment are explicitly verified.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
