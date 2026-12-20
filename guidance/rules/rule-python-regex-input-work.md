---
name: rule-python-regex-input-work
description: "Check Python regular-expression work on a failing input."
license: MIT
---

# Check Python regular-expression work on a failing input.

## Activation

Apply when a regex processes externally supplied variable-length text. Exclude rewriting a small trusted fixed-pattern lookup without a risk.

## Execution

Inspect nested repetition and ambiguous alternatives at the actual input boundary. Prefer a simpler deterministic parsing step when it preserves the contract, and retain an existing size bound. A fast matching example does not establish bounded failure-path behavior.

## Verification

Use a small increasing series of near-matching rejected strings; record observed cost and reject unsupported claims about unmeasured input sizes.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
