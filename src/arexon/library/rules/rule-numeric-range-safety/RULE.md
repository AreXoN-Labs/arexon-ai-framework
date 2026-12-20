---
name: rule-numeric-range-safety
description: "Check numeric ranges before arithmetic-dependent allocation or indexing."
license: MIT
---

# Check numeric ranges before arithmetic-dependent allocation or indexing.

## Activation

Apply when a numeric value controls size, count, offset or a bounded calculation. Do not apply to changing a scientifically justified range merely to fit convenient tests. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify the quantity's unit, legal interval and representation before using it as an index, byte count or iteration limit. Keep user-supplied values distinct from internally derived bounded quantities.

2. Check conversion, multiplication and addition at the point where they can overflow or lose relevant precision. A valid element count can still produce an invalid byte count after scaling.

3. Define behavior for negative values, zero, the largest supported value and non-finite numeric input where that representation permits it. Avoid silently clipping an invalid request into an apparently successful smaller operation.

4. Test boundaries around the actual limit, including compound expressions. Preserve the requested operation's completion semantics so a rejected or truncated calculation is not reported as a complete result.

## Acceptance

- Allocation and indexing use a validated quantity in the intended unit.
- Overflow, precision loss and out-of-range behavior are observable.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
