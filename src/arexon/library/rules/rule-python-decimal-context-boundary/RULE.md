---
name: rule-python-decimal-context-boundary
description: "Keep Decimal precision and rounding local to the intended calculation."
license: MIT
---

# Keep Decimal precision and rounding local to the intended calculation.

## Activation

Apply when Decimal arithmetic changes precision or rounding behavior. Exclude assuming Decimal removes uncertainty in source measurements.

## Execution

Declare precision and rounding where the calculation needs them, using a local context instead of mutating unrelated process-wide arithmetic. Construct values from exact supported inputs rather than silently importing binary floating approximation. Preserve units and the documented final rounding boundary.

## Verification

Execute an independent calculation before and after the operation to confirm surrounding Decimal context is unchanged; check a rounding-boundary value.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
