---
name: specialist-time-date-api-contracts
description: "Keep API time values and intervals unambiguous. Use when APIs exchange timestamps, local dates, durations or scheduling intervals."
license: MIT
---

# Keep API time values and intervals unambiguous

## Activation

Use when APIs exchange timestamps, local dates, durations or scheduling intervals. Do not use for domain forecasting or time-series analysis outside an interface contract.

## Procedure

1. Classify each value as an instant, a local calendar value or an elapsed duration. Preserve that distinction in serialized fields and avoid converting a date-only value into an arbitrary midnight instant.

2. Define accepted offsets, precision and interval endpoints using the existing API conventions. Normalize only when it preserves meaning, retaining the original zone where future local scheduling depends on it.

3. Handle missing offsets and ambiguous local times explicitly. Do not let the machine local timezone choose behavior silently for input that claims to identify a unique instant.

4. Exercise daylight-saving transitions, fractional precision and adjacent interval boundaries. Verify round trips through actual serializers and parsers rather than comparing formatted strings alone.

## Variant and failure path

A recurring local appointment and a fixed UTC interval evolve differently across daylight-saving changes. Model the intended operation explicitly; adding twenty-four hours is not universally equivalent to the next local calendar day.

## Acceptance

- Boundary tests demonstrate precise timezone and interval semantics under the supported parser.
- Round trips preserve the intended instant or calendar meaning without host-timezone-dependent behavior.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
