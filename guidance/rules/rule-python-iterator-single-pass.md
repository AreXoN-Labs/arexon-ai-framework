---
name: rule-python-iterator-single-pass
description: "Respect single-pass Python iterator consumption."
license: MIT
---

# Respect single-pass Python iterator consumption.

## Activation

Apply when code counts, validates or retries an iterator before using it. Exclude a documented reusable immutable sequence.

## Execution

Do not consume an iterator to inspect it and then assume the original elements remain available. Combine validation with consumption, explicitly retain only a bounded required prefix, or require a reusable sequence when the caller contract needs multiple passes.

## Verification

Test with a real generator rather than only a list, including empty input and early failure; required elements must not disappear during preliminary inspection.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
