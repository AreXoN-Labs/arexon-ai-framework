---
name: specialist-xlsx-chart-integrity
description: "Keep spreadsheet charts faithful to source ranges."
license: MIT
---

# Keep spreadsheet charts faithful to source ranges.

## Activation

Use when an XLSX chart must communicate current workbook data. Do not use for changing axis ranges or omitted series solely to make a trend look stronger. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Map every series, category label and title to its source range. Include hidden rows, blanks and error cells according to the chart's actual settings rather than assuming they are excluded.

2. Check category alignment, date-axis behavior and units on secondary axes. Make any truncation or logarithmic scale explicit and appropriate to the comparison being requested.

3. Update the smallest intended chart element through available approved tools. Preserve the underlying values and check that newly inserted rows are included where the chart promises dynamic coverage.

4. Render the chart when an appropriate consumer is available and reconcile several plotted values with cells. If rendering is unavailable, report the range inspection separately from visual correctness.

## Acceptance

- Series and category labels match the intended source values.
- Axis choices and excluded observations are explicit and cannot silently distort interpretation.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
