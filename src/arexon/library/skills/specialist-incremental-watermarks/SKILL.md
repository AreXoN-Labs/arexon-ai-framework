---
name: specialist-incremental-watermarks
description: "Design incremental ingestion watermarks that do not lose late or corrected records."
license: MIT
---

# Incremental Watermarks

## Activation
- Use when a pipeline selects new data using offsets or timestamp watermarks.
- Do not use for full-snapshot ingestion with no incremental cursor.

## Procedure
1. Define what the watermark measures: source ordering, modification time or event time. Inspect whether values can repeat, arrive late, move backwards or change after ingestion; a timestamp maximum is not automatically a complete cursor.
2. Specify a deterministic tie breaker and overlap policy. Separate the last fetched position from the last durably published position, and retain enough source identity to deduplicate records re-read through the overlap window.
3. Exercise late arrivals, equal timestamps, corrected old records and an empty interval. Verify how the source exposes deletions or changes that fall outside the ordinary window; do not silently call these unsupported cases complete ingestion.
4. Advance the committed watermark only after the corresponding destination effect is known. Following a failure, reconcile destination state before resuming; report the coverage gap when source retention has already removed unread records.

## Acceptance
- Boundary fixtures with equal timestamps and late arrivals are ingested once without omission.
- A failed publication leaves the committed watermark at a recoverable, evidenced position.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
