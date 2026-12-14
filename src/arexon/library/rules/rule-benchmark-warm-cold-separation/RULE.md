---
name: rule-benchmark-warm-cold-separation
description: "Declare cold and warm cache conditions before comparing runs."
license: MIT
---

# Declare cold and warm cache conditions before comparing runs.

## Activation

Apply when timing results depend on startup or cache state. Exclude clearing caches that the test does not own.

## Execution

Keep initialization, first use and steady reuse as separate comparable observations. Do not give one arm a populated cache and another a cold runtime without recording that design. Preserve the actual user workload and preparation costs when deciding which mode matters.

## Verification

Run only justified paired observations and report the declared warm-up, sample count and remaining variability rather than selecting the best repetition.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
