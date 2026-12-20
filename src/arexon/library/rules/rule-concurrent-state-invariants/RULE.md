---
name: rule-concurrent-state-invariants
description: "Protect compound state invariants across concurrent operations."
license: MIT
---

# Protect compound state invariants across concurrent operations.

## Activation

Apply when multiple execution paths read or mutate shared state. Do not apply to adding locks to isolated immutable data without a sharing requirement. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. State the invariant spanning the shared values before choosing synchronization. Individually thread-safe containers do not make a read-check-write sequence or a relationship across containers atomic.

2. Choose an ownership, lock or transaction boundary that covers the whole decision and mutation. Keep callbacks or blocking work outside a critical section when the contract permits that separation safely.

3. Define visibility and ordering of the resulting observation. Do not infer completion from queued work or publish a partially updated snapshot as though every related field belongs to one coherent revision.

4. Use explicit barriers or controlled scheduling to exercise a conflicting interleaving. Verify both the accepted result and rejected contender without relying on arbitrary sleeps to make a race unlikely.

## Acceptance

- The compound invariant holds across the tested interleaving.
- Published observations identify a coherent state or explicit partial outcome.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
