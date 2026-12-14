---
name: specialist-phoenix-liveview
description: "Preserve LiveView state across mounts and events. Use when Phoenix LiveView screens change mounts, assigns or server-driven interactions."
license: MIT
---

# Preserve LiveView state across mounts and events

## Activation

Use when Phoenix LiveView screens change mounts, assigns or server-driven interactions. Do not use for static Phoenix pages with no LiveView lifecycle requirement.

## Procedure

1. Identify disconnected render and connected mount behavior separately. Decide which data must be loaded in each phase and avoid duplicating externally visible effects during both mounts.

2. Keep assigns derived from explicit socket state and event inputs. Validate event payloads at the boundary and avoid trusting form strings as already typed domain values.

3. Inspect temporary assigns, stream updates and component identity when modifying collections. Stable IDs must preserve the correct row state across insertion, deletion and reordering.

4. Exercise initial render, connected events and reconnection using the project LiveView test tools. Include invalid form input and a failing asynchronous update without relying on visual output alone.

## Variant and failure path

A reconnect can rebuild server state while the browser still shows earlier content. Restore only state supported by the existing session or URL contract, and avoid treating old client rendering as durable server state.

## Acceptance

- LiveView tests preserve event results and stable collection identity across updates.
- Mount and reconnect paths do not duplicate required effects or conceal invalid event payloads.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
