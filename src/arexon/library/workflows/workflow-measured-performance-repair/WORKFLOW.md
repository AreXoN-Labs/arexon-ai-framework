---
name: workflow-measured-performance-repair
description: "Carry a measured regression through cause isolation and comparable verification."
license: MIT
---

# Carry a measured regression through cause isolation and comparable verification.

## Activation

Use when an existing task has evidenced time or resource regression. Exclude optimizing a synthetic workload unrelated to the user-visible operation. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Pin the representative task, earlier evidence and current artifact. State the performance symptom alongside the correctness result that both versions must produce, preserving failed attempts and environmental differences in the baseline.

2. Separate preparation, main work and cleanup costs, then use available observations to isolate the hot path. Prefer removing evidenced redundant work before adding concurrency or another dependency.

3. Implement one focused repair and compare the same inputs under relevant cold and reusable-state conditions. Review correctness, memory and variability without omitting shifted startup, request or selection costs.

4. Deliver the correction or an honest inconclusive result with exact observations. Do not demand strict improvement when the baseline already meets the target or variance hides a difference; record remaining resource and workload limits.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- Measured conclusions refer to comparable complete workloads.
- Correctness, overhead and resource tradeoffs survive the performance summary.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
