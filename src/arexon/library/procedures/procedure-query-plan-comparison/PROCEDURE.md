---
name: procedure-query-plan-comparison
description: "Compare query plans while preserving result and workload equivalence."
license: MIT
---

# Compare query plans while preserving result and workload equivalence.

## Activation

Use when a concrete query needs an evidenced performance explanation. Exclude running mutating explain paths on live data without authorization. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Pin the query, parameter distribution, provider version and relevant data snapshot. Define the required result set before comparing planner estimates or changing query structure.

2. Inspect available plans and distinguish estimated cardinalities from actual execution observations. A cheaper estimated plan does not establish faster runtime or equivalent semantics.

3. Test the proposed query or index use in the approved environment with representative empty, skewed and common parameters. Reconcile detailed results and aggregates independently, retaining failed or slow executions.

4. Report observed time, resource use and plan conditions with uncertainty. Keep production plan-cache behavior, live index creation and provider variants outside any unexecuted claim or implied permission.

## Acceptance

- Compared queries retain the intended results under equivalent conditions.
- Estimated cost and actual performance are reported separately.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
