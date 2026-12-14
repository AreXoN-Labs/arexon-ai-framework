---
name: specialist-frontend-bundle-analysis
description: "Reduce frontend bundle cost without changing behavior. Use when a frontend build has a measured loading or JavaScript-size problem."
license: MIT
---

# Reduce frontend bundle cost without changing behavior

## Activation

Use when a frontend build has a measured loading or JavaScript-size problem. Do not use for removing dependencies based only on package names or introducing a new build tool.

## Procedure

1. Capture the actual production build and identify initial-route versus deferred chunks. Separate compressed transfer size from parsed JavaScript and runtime initialization cost before choosing the target.

2. Trace the large dependency path through imports and package exports. Prefer a narrower supported entry point or an existing lazy boundary where the feature is not needed for initial interaction.

3. Check duplication, side-effect declarations and dynamic-import behavior. Avoid assuming tree shaking removes code when module format or package metadata prevents that optimization.

4. Rebuild using the same settings and exercise the affected feature after lazy loading. Record both before/after artifact sizes and any changed request or initialization cost without claiming real token savings.

## Variant and failure path

Splitting a tiny shared utility into another request can worsen startup despite smaller initial JavaScript. Evaluate the route actual request sequence and cache behavior, keeping the measurement workload comparable.

## Acceptance

- The named build artifact shrinks under the same settings while the feature still functions.
- Measurements distinguish transfer, parsing and deferred request costs and expose any shifted latency or duplication.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
