---
name: specialist-stream-deduplication
description: "Deduplicate stream delivery using explicit identity, retention and replay boundaries."
license: MIT
---

# Stream Deduplication

## Activation
- Use when an at-least-once stream can deliver the same logical event repeatedly.
- Do not use for similar records that are legitimately separate events.

## Procedure
1. Define logical event identity from the producer contract. Distinguish an identical retry from two valid events with equal payloads; a content hash alone may collapse legitimate repeated measurements or purchases.
2. Choose the deduplication scope and retention horizon from replay guarantees. Account for partition reassignment, consumer restart and delayed duplicates, and explain what happens when an event returns after its identity has expired.
3. Bind state updates and output publication using the destination's actual transactional or reconciliation mechanism. Do not promise exactly-once end-to-end effects merely because the consumer remembers an identifier.
4. Replay a trace with duplicate identifiers, changed payload under one identifier, delayed events and a failure near output acknowledgement. Quarantine conflicting identities instead of silently choosing a value, and expose any unresolved external effect.

## Acceptance
- Duplicate delivery of one logical event produces one declared output effect within the supported horizon.
- Equal payloads with distinct valid identities remain distinct, and conflicting identity reuse is visible.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
