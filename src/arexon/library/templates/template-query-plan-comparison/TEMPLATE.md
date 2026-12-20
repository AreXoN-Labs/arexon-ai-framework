---
name: template-query-plan-comparison
description: "Record a query-plan comparison with result and parameter evidence."
license: MIT
---

# Record a query-plan comparison with result and parameter evidence.

## Activation

Use when a database query change is assessed for performance. Exclude treating planner cost estimates as measured runtime. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- query: {baseline_sql, candidate_sql, provider_version, data_cut, result_contract}.
- cases: [{parameters, cardinality_shape, cache_conditions, plan_identity, actual_observations}].
- decision: {result_reconciliation, resource_tradeoffs, unsupported_live_behavior, next_action}.

1. Include common and skewed parameter cases under comparable data conditions. Mark whether a plan is estimated or actually executed, particularly when execution could mutate data or access live resources.

2. Compare detailed result identities before recommending a speed improvement. A lower row count can indicate incorrect filtering rather than a better plan, and a cached plan may not generalize to another parameter population. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- Plan observations match explicit workload conditions.
- Correctness and measured performance are separate required conclusions.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
