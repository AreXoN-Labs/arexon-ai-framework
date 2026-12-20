---
name: specialist-floating-point-stability
description: "Diagnose floating-point error without hiding numerical instability."
license: MIT
---

# Diagnose floating-point error without hiding numerical instability.

## Activation

Use when a numerical calculation loses accuracy across scale or precision changes. Do not use for replacing justified tolerances with arbitrary rounding until tests pass. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the mathematical quantity, expected scale and floating-point representation. Separate input uncertainty, conditioning of the problem and instability introduced by the chosen algorithm.

2. Construct a cancellation or extreme-scale counterexample using the existing numerical stack. Prefer a stable reformulation when available rather than adding precision without explaining the error mechanism.

3. Choose absolute and relative tolerances according to the quantity and its behavior near zero. Inspect overflow, underflow, non-finite results and domain restrictions before comparing ordinary outputs.

4. Compare selected cases with an independent analytic or higher-precision reference when available. Record that reference's limits and test both typical and adversarial scales without claiming every finite result is accurate.

## Acceptance

- Errors are bounded against a stated reference and scale-aware criterion.
- Non-finite and unstable cases cannot be mislabeled as acceptable rounding noise.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
