---
name: procedure-reproduce-fix-review
description: "Carry a defect from reproduction to reviewed repair. Use for a concrete defect requiring implementation and independent acceptance evidence."
license: MIT
---

# Carry a defect from reproduction to reviewed repair

## Activation

Use for a concrete defect requiring implementation and independent acceptance evidence. Do not expand into unrelated cleanup or repeat failed operations without a new observation. Blueprint only; current authority still applies.

## Procedure

1. Capture a minimal permitted reproducer with expected and observed behavior. Pin the relevant input and current artifact so another worker can exercise the same failure.

2. Form a cause hypothesis and add a discriminating regression before changing the implementation. Preserve the failing result instead of rewriting expectations to match existing output.

3. Fix the owning boundary and run the failing case plus directly affected regression. Check partial input or cleanup when the defect involves interrupted work.

4. Hand the exact new digest, requirement and results to a reviewer independent of the author. Resolve substantiated findings and invalidate approval if reviewed bytes change.

5. Close with observed behavior, remaining limits and a retained reproduction. Do not equate implementation, test execution and independent review as interchangeable proof.

## Acceptance

- The original counterexample now passes and the expected failure boundary remains tested.
- Independent review identifies the exact repaired artifact and reports any unresolved required check.

Keep phase inputs, artifact IDs and observed outcomes in the existing task record. Block only dependent work.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; execution and qualification remain separate.
