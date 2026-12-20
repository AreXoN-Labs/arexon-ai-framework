---
name: rule-batching-total-latency
description: "Include queue waiting when evaluating a batching improvement."
license: MIT
---

# Include queue waiting when evaluating a batching improvement.

## Activation

Apply when batching raises throughput but delays individual results. Exclude comparing unlike workloads or ignoring rejected requests.

## Execution

Measure arrival-to-result latency as well as batch processing time. Bound batch size and waiting window through the existing owner, and preserve per-request identity and failure results. A faster kernel cannot justify a slower user path without stating that tradeoff.

## Verification

Exercise sparse and saturated arrivals and report total latency, completed work and rejected or cancelled requests together.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
