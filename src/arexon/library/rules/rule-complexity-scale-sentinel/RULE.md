---
name: rule-complexity-scale-sentinel
description: "Check whether added work changes growth at the relevant input scale."
license: MIT
---

# Check whether added work changes growth at the relevant input scale.

## Activation

Apply when a hot path introduces nested scans or repeated preprocessing. Exclude claiming asymptotic complexity from one timing point.

## Execution

Inspect the actual operations as the input grows and construct a bounded scale comparison that can expose the suspected repeated work. Keep workload shape, output correctness and initialization consistent. Avoid replacing a stable implementation solely because a microbenchmark favors a small unrelated case.

## Verification

Use at least two meaningful sizes or an operation counter and state what growth was observed, without claiming an unmeasured universal complexity bound.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
