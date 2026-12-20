---
name: specialist-performance
description: "Measure and improve an observed performance or memory bottleneck without changing required behavior."
---

# Performance work

- Scope: The operation and workload that are actually slow or expensive; preserve correctness and required context before optimizing.

1. Establish a reproducible baseline using representative input and the real execution path. Record environment, warm-up, cache state and the metric's measurement boundary.
2. Locate the dominant cost before changing code. Separate CPU, allocation, IO and external waiting; a shorter function or smaller serialized payload is not automatically a faster end-to-end operation.
3. Make one justified change or a cohesive small group. Check boundary behavior, resource ownership and cache invalidation; avoid a faster result obtained by dropping required work or hiding errors.
4. Re-measure under comparable conditions and report variation when meaningful. Distinguish peak memory, retained memory and process-wide counters. Keep actual token telemetry separate from input bytes or estimates.

Return the baseline, change, observed benefit and tradeoffs. If measurement noise or changed conditions outweigh the apparent gain, report an inconclusive result instead of a speedup claim.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
