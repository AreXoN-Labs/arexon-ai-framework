---
name: specialist-queue-backpressure
description: "Keep queued work bounded while preserving ownership, acknowledgements and cancellation semantics."
license: MIT
---

# Queue Backpressure

## Activation
- Use when a producer can exceed a worker or downstream service's capacity.
- Do not use for adding an unbounded queue to hide slow processing.

## Procedure
1. Measure arrival rate, service rate, queue age and resource use at the actual bottleneck. Distinguish a short burst from sustained overload and identify which callers can wait, be rejected or use a declared degraded mode.
2. Set bounded queue and concurrency behavior consistent with task priority and capacity. Reserve required work before optional expansion, and avoid silently dropping accepted items or starving one tenant behind another.
3. Test overload, worker failure, cancellation and an interrupted acknowledgement using synthetic owned jobs. A dequeued item is not completed work; preserve operation identity and distinguish pending, completed and uncertain effects.
4. Observe recovery after pressure subsides, including stale queued work and retry amplification. Report rejected or expired jobs with their denominators. Do not claim durability from RAM buffering, or add background workers and external services merely because a local cooperative consumer needs a smaller queue.

## Acceptance
- Overload remains bounded and every accepted job has an explicit lifecycle outcome.
- Worker/acknowledgement failures do not silently lose work or blindly duplicate completed effects.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
