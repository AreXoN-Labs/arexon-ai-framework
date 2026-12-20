---
name: command-evolve-protobuf-message
description: "Evolve a protobuf message while preserving supported readers."
license: MIT
---

# Evolve a protobuf message while preserving supported readers.

## Activation

Use when gRPC message fields or RPC interaction shapes change. Exclude assuming regenerated local clients prove old-wire compatibility.

## Preparation

Prepare the task context with `./arexon command command-evolve-protobuf-message "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Inspect field numbers, reserved identifiers and the generated clients the product still supports. Define presence semantics for omitted values separately from explicit defaults.

2. Preserve removed identifiers and choose a compatible field evolution. Treat changing unary to streaming as an interaction migration rather than a harmless message edit.

3. Exercise old/new payload combinations, unknown fields and a failed stream termination using the approved toolchain. Distinguish received messages from successful terminal RPC completion.

## Acceptance

- Supported wire combinations preserve field meaning and reserved identifiers.
- Cancellation and terminal failure cannot be confused with completed stream delivery.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
