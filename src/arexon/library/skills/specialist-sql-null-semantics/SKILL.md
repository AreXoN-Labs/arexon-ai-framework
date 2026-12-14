---
name: specialist-sql-null-semantics
description: "Test SQL query meaning around NULLs, outer joins and aggregate denominators."
license: MIT
---

# Sql Null Semantics

## Activation
- Use when NULL or missing relationships can change query membership or metrics.
- Do not use for rewriting SQL syntax with no nullable-input behavior.

## Procedure
1. State what absent, unknown and not-applicable values mean in the dataset. Do not replace them with a zero or empty string before establishing whether that changes the question.
2. Create a tiny fixture containing nulls, legitimate zeros, empty values and unmatched join keys. Evaluate comparisons, membership predicates, outer-join filters and aggregates under the actual engine's semantics.
3. Trace the denominator for counts, sums and ratios, and inspect whether filtering after an outer join unintentionally removes the unmatched population. Prefer an explicit expression of the intended behavior over a broad null-coalescing workaround.
4. Compare results with a hand-derived expectation and test both populated and empty groups. Record any engine-specific behavior or portability limitation. If the meaning of missing input is unresolved, expose that semantic choice instead of encoding a convenient default in the query.

## Acceptance
- Null, zero and unmatched fixtures produce independently calculated membership and aggregates.
- The query's denominator and intentional treatment of unknown values are visible to consumers.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
