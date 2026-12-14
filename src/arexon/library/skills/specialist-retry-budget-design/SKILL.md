---
name: specialist-retry-budget-design
description: "Bound retries by failure class, idempotency and total workload rather than optimistic success paths."
license: MIT
---

# Retry Budget Design

## Activation
- Use when a task or service retries requests after errors or uncertain acknowledgements.
- Do not use for repeating a previously denied platform operation without new authorization or evidence.

## Procedure
1. Classify failures by whether retry can change the outcome and whether the effect may already have occurred. Separate invalid input, authorization denial, transient unavailability and unknown commit acknowledgement.
2. Define a stable logical operation identity and the receiver's actual idempotency or reconciliation support. Retrying a fresh request ID can duplicate a committed effect even when the previous client timed out.
3. Choose bounded attempts, elapsed time and shared resource allowance from the task requirement. Include retry and child overhead in the parent budget, and use appropriate spacing without synchronizing all clients into a new overload burst.
4. Exercise failure before dispatch, after commit and during cancellation using controlled fixtures. Preserve completed effects and stop automatic replay when state is unknown. A repeated identical failure without new evidence should trigger diagnosis rather than another renamed wrapper or unbounded fallback route.

## Acceptance
- Retry fixtures preserve one logical effect and keep unknown acknowledgements unresolved until reconciliation.
- All attempts and their resource cost remain within the declared shared budget and cancellation behavior.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
