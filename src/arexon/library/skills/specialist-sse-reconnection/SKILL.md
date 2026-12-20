---
name: specialist-sse-reconnection
description: "Deliver resumable Server-Sent Events. Use when HTTP event streams require event IDs, reconnect behavior or incremental parsing."
license: MIT
---

# Deliver resumable Server-Sent Events

## Activation

Use when HTTP event streams require event IDs, reconnect behavior or incremental parsing. Do not use for bidirectional command protocols that need client messages over the same connection.

## Procedure

1. Identify whether the client uses EventSource or a custom streaming parser. Define event names, data framing and the meaning of an event ID before implementing reconnection.

2. Preserve multi-line data and blank-line event termination across arbitrary transport chunks. Do not equate a network chunk with a complete SSE event or discard a partial line prematurely.

3. Define cursor retention and Last-Event-ID behavior with the server existing semantics. Distinguish a replayed event from a new event and bound client-side buffering during interruptions.

4. Exercise UTF-8 boundaries, heartbeats, reconnect after a completed event and disconnect in the middle of an event. Verify application cleanup when the consumer intentionally closes the stream.

## Variant and failure path

An emitted event with no durable replay source cannot promise lossless recovery. Report that limit and avoid claiming exactly-once processing simply because every event includes an identifier.

## Acceptance

- Parser tests preserve event boundaries and data across split input chunks.
- Reconnection tests demonstrate the declared cursor and duplicate policy without treating an incomplete event as complete.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
