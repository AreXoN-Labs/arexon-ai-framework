---
name: specialist-container-resource-sizing
description: "Size container CPU, memory and concurrency from a representative bounded workload."
license: MIT
---

# Container Resource Sizing

## Activation
- Use when container workloads show throttling, memory pressure or uncertain resource requirements.
- Do not use for raising limits without measuring the owning bottleneck.

## Procedure
1. Define representative arrival rates, request sizes and startup behavior. Measure application demand, queueing, peak/retained memory and any existing runtime limits before selecting new reservations or ceilings.
2. Distinguish CPU saturation from throttling and allocation peaks from leaks. Correlate termination or stall evidence with the actual container/runtime counters rather than treating every failed process as an out-of-memory event.
3. Exercise steady, burst and cold-start cases under a small justified set of configurations. Keep required validation and cleanup enabled so resource reductions cannot produce a faster but incomplete result.
4. Report tail latency, rejected work and effects on neighboring workloads alongside throughput. State measurement noise and unavailable host observations. Prefer a scoped setting or concurrency correction over an arbitrary global increase, and preserve the established recovery behavior when a real limit is reached.

## Acceptance
- Comparable workload cases expose CPU, memory, queueing and failure behavior under declared limits.
- The chosen configuration meets the stated objective without silently dropping required work or exhausting neighbors.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
