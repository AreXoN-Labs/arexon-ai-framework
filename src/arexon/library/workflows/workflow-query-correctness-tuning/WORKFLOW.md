---
name: workflow-query-correctness-tuning
description: "Tune a query while retaining its intended population and result semantics."
license: MIT
---

# Tune a query while retaining its intended population and result semantics.

## Activation

Use when a measured query bottleneck has representative data and parameters. Exclude accepting a faster query that drops required rows or changes NULL meaning. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Freeze the query, expected result contract and representative parameter population. Record provider and data-cut identities before interpreting a changed planner estimate or selecting an optimization.

2. Compare estimated and available actual plans to locate an evidenced mechanism. Include skew, unmatched rows and nullable fields that can affect both semantics and observed cost.

3. Apply the smallest assigned query or supported index-use change in the approved environment. Reconcile detailed results and aggregates independently, then compare actual time and resource observations under equivalent conditions.

4. Review ordering, duplicate handling and measured tradeoffs against the final artifact. Keep live index creation, production cache behavior and unexecuted provider variants outside any implied qualification; a lower planner estimate is not a measured improvement.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- The optimized query preserves the required result set and meaning.
- Performance conclusions distinguish estimates from comparable actual observations.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
