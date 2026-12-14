---
name: procedure-performance-regression-repair
description: "Repair a measured performance regression without changing the workload."
license: MIT
---

# Repair a measured performance regression without changing the workload.

## Activation

Use when a known operation became slower or more resource-intensive. Exclude optimizing based on intuition or reducing required work to improve a number. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Pin the earlier and current input, configuration and observed symptom. Separate time spent preparing context or fixtures from the operation being investigated, while retaining both in total cost.

2. Find the evidenced hot path through already available timing or allocation tools. Prefer removing redundant work or restoring a valid cache boundary before adding concurrency or another dependency.

3. Apply one focused correction and repeat the same correctness and performance checks. Include cold and reusable-state conditions where the regression depends on cache behavior, keeping actual measurements separate from estimates.

4. Assess variability and any tradeoff in memory, startup or failure handling. If the baseline was already optimal or the difference is inconclusive, report that honestly instead of manufacturing a mandatory improvement.

## Acceptance

- Comparable observations support the correction without omitted required work.
- Correctness, memory and uncertainty remain visible beside elapsed time.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
