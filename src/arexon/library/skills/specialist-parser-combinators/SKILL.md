---
name: specialist-parser-combinators
description: "Keep incremental parser progress and errors explicit. Use when a parser consumes structured text with alternatives, recursion or partial input."
license: MIT
---

# Keep incremental parser progress and errors explicit

## Activation

Use when a parser consumes structured text with alternatives, recursion or partial input. Do not use for replacing an adequate standard parser without a grammar or streaming requirement.

## Procedure

1. Write the grammar boundary and consumption contract before composing parser functions. Distinguish success, recoverable alternative mismatch, malformed input and a need for more bytes.

2. Ensure repeated parsers either consume input or terminate. Bound recursion and retained input according to the existing parser interface so an empty-matching branch cannot produce an infinite loop.

3. Keep source offsets and useful failure expectations when trying alternatives. Backtrack only over input whose consumption has not already caused an externally visible effect.

4. Exercise a valid prefix, trailing garbage, ambiguous alternatives and end-of-input in each relevant token. Compare chunked and complete-input parsing under the promised incremental semantics.

## Variant and failure path

A parser that accepts a prefix is not necessarily a validator for the full document. Require explicit exhaustion at the outer boundary and preserve partial-input state when another chunk may legitimately complete the value.

## Acceptance

- Malformed and incomplete inputs remain distinguishable with stable source locations.
- Repetition and alternative tests finish within declared bounds and cannot accept trailing garbage as a complete document.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
