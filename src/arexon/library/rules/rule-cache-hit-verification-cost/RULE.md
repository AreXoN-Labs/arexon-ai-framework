---
name: rule-cache-hit-verification-cost
description: "Account for work still performed on a cache hit."
license: MIT
---

# Account for work still performed on a cache hit.

## Activation

Apply when cache reuse is reported as avoiding preparation cost. Exclude skipping required freshness checks to improve a benchmark.

## Execution

Measure lookup, source re-acquisition and integrity work that the reader contract still requires. Separate saved decoding or selection work from bytes physically read and from actual model tokens. Keep invalidation dimensions and warm-up treatment visible in the comparison.

## Verification

Compare equivalent cold and valid-warm calls with all required checks enabled; record hit counts and remaining observed work.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
