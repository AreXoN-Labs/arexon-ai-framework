---
name: command-stabilize-websocket-reconnect
description: "Reconnect a WebSocket without duplicating handlers or effects."
license: MIT
---

# Reconnect a WebSocket without duplicating handlers or effects.

## Activation

Use when a connection reconnects with stale subscriptions or unbounded pending sends. Exclude one-shot requests that do not need a persistent connection.

## Preparation

Prepare the task context with `./arexon command command-stabilize-websocket-reconnect "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify connection-state ownership, pending messages and application acknowledgments. Reproduce a disconnect while a subscription or outbound operation is still pending.

2. Reestablish only required subscriptions with known identifiers and bound the send queue. Do not replay a non-repeatable command solely because the socket opened again.

3. Test repeated reconnect, malformed inbound data and shutdown during reconnect. Observe active listener count, queue disposition and application-level completion separately from transport connection.

## Acceptance

- Reconnection leaves one active handler set and bounded pending work.
- Uncertain commands and duplicate delivery remain explicit.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
