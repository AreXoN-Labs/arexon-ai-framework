---
name: specialist-websocket-lifecycle
description: "Manage WebSocket connection state and delivery. Use when applications maintain WebSocket connections, reconnects or message queues."
license: MIT
---

# Manage WebSocket connection state and delivery

## Activation

Use when applications maintain WebSocket connections, reconnects or message queues. Do not use for using a persistent connection for a one-shot request without a streaming need.

## Procedure

1. Define connection states from opening through closing and the owner of reconnect attempts. Specify which messages are queued, rejected or dropped while the connection is unavailable.

2. Bound outbound queues and validate message ordering assumptions. Separate transport delivery from application acknowledgment when the task depends on a message being processed, not merely sent.

3. Handle close codes, half-open detection and cancellation using the existing client or server library. Ensure reconnect cannot register duplicate handlers or replay a non-repeatable command blindly.

4. Exercise disconnect during send, malformed inbound messages and shutdown while reconnecting. Observe listener cleanup and queued-message disposition through controlled transport boundaries.

## Variant and failure path

A connection reopening does not restore application subscriptions automatically. Reestablish only the required subscriptions with known cursors or identifiers and test duplicate delivery if the server resumes from an earlier position.

## Acceptance

- Lifecycle tests leave one active handler set and no unbounded reconnect or send queue.
- Message completion and replay guarantees are stated separately from successful socket connection.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
