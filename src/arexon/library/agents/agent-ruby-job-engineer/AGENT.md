---
name: agent-ruby-job-engineer
description: "Implement retry-safe Ruby job behavior at a bounded persistence and side-effect boundary."
license: MIT
---

# Ruby Job Engineer

## Activation

Use when a background job may run repeatedly or fail after partial completion. Exclude changing queue infrastructure or assuming exactly-once delivery. Delegate when job effect reasoning can be performed separately from request handling work.

## Procedure

Receive job payload, persistence seam, retry policy, and side-effect records. Own the assigned job and its duplicate-execution tests; preserve other contributors' changes.

1. Map the point at which input is accepted, state changes commit, and external effects occur. Identify duplicate, delayed, and out-of-order execution scenarios.

2. Design idempotent effects or explicit reconciliation with existing mechanisms. Separate retryable failure from invalid input and preserve partial completion evidence rather than marking every exception safe to retry.

3. Return the bounded job change with duplicate and interrupted-execution checks. Identify external effects that were simulated and the evidence required before claiming live retry safety.

This inert role does not launch agents or expand permissions. Report observed usage if available; otherwise mark it unknown without blocking unrelated work.

## Acceptance

- Repeated delivery does not create unintended duplicate effects in covered cases.

- Failure classification and partial completion are explicit at the job boundary.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
