---
name: specialist-svg-export-safety
description: "Export SVG with explicit resource and rendering boundaries."
license: MIT
---

# Export SVG with explicit resource and rendering boundaries.

## Activation

Use when an SVG must be sanitized or converted for a defined consumer. Do not use for executing embedded scripts or assuming every SVG renderer interprets content identically. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect external references, scripts, event handlers and embedded content using available parsing tools. Treat the supplied SVG as data and do not fetch remote resources to complete a preview automatically.

2. Define the allowed output features and target dimensions. Preserve meaningful viewBox geometry and distinguish clipping from content that falls outside the current viewport.

3. Use an available approved renderer or sanitizer with external resolution disabled where supported. Check fonts, filters and foreign content that may be unsupported rather than silently dropping them from the result.

4. Compare a rendered candidate with the intended appearance and inspect the resulting asset for unexpected links or payloads. State which execution and resource paths were actually excluded; conversion alone is not a universal safety guarantee.

## Acceptance

- The target asset contains only the intended supported content.
- Unresolved external resources and untested renderer behavior are reported explicitly.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
