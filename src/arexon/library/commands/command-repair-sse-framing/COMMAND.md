---
name: command-repair-sse-framing
description: "Repair SSE event framing across chunks and reconnects."
license: MIT
---

# Repair SSE event framing across chunks and reconnects.

## Activation

Use when HTTP event chunks are mistaken for complete application events. Exclude bidirectional messaging requiring client writes over the connection.

## Preparation

Prepare the task context with `./arexon command command-repair-sse-framing "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify the event parser, event IDs and replay retention contract. Prepare input that splits UTF-8 bytes, lines and a multi-line event across transport chunks.

2. Preserve partial lines until completed and terminate events only at the protocol boundary. Keep heartbeat handling separate from application data.

3. Test disconnect in an unfinished event and reconnect after a completed one. Verify cursor and duplicate semantics without claiming lossless or exactly-once behavior from IDs alone.

## Acceptance

- Chunk boundaries cannot corrupt or prematurely finalize an event.
- Reconnect behavior matches the actual replay source and cursor contract.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
