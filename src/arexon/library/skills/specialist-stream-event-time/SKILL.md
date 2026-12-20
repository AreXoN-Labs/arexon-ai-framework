---
name: specialist-stream-event-time
description: "Define event-time windows and late-data behavior for a streaming computation."
license: MIT
---

# Stream Event Time

## Activation
- Use when windowed streaming results depend on event timestamps and watermarks.
- Do not use for batch reports grouped only by a fixed calendar date.

## Procedure
1. State the event timestamp, window definition and clock assumptions. Separate event time from processing time and describe how partition watermarks combine; an idle partition or skewed producer can change when a window appears complete.
2. Define allowed lateness, correction and retention behavior. Decide whether late events update an earlier result, create a revision or enter a quarantine stream, and make that decision visible to downstream consumers.
3. Construct a trace with out-of-order events, an idle source, a future timestamp and a restart. Follow each event through the expected window and revision sequence without using arrival order as an unspoken tie breaker.
4. Measure buffered state and checkpoint interaction for the chosen policy. Reject a configuration that requires unbounded retention or silently drops required corrections, and report which late-data cases were actually observed.

## Acceptance
- A deterministic event trace produces the declared windows and late revisions.
- Idle or skewed inputs have bounded, visible effects on completeness and retained state.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
