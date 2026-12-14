---
name: specialist-grpc-protobuf-evolution
description: "Preserve protobuf wire and RPC compatibility. Use when gRPC services evolve messages, fields or streaming RPC shapes."
license: MIT
---

# Preserve protobuf wire and RPC compatibility

## Activation

Use when gRPC services evolve messages, fields or streaming RPC shapes. Do not use for changing transport protocols without a concrete compatibility requirement.

## Procedure

1. Inspect field numbers, reserved names and the generated clients actually supported. Keep removed field identifiers reserved and distinguish wire compatibility from source compatibility in generated code.

2. Define presence semantics for omitted values, explicit defaults and optional fields. Avoid using a default scalar value to infer whether a caller supplied a meaningful observation.

3. Trace RPC deadline, cancellation and status propagation into the operation. For streams, define how partial messages and terminal status affect whether the caller can treat work as complete.

4. Generate through the project existing toolchain when available and exercise old/new message combinations. Include unknown fields and a terminated stream rather than only testing freshly regenerated clients.

## Variant and failure path

Changing a unary operation into streaming is a new interaction contract even when message fields match. Introduce a compatible RPC boundary or migration and verify terminal completion separately from received messages.

## Acceptance

- Reserved identifiers and supported old/new payload combinations retain their declared behavior.
- RPC tests distinguish valid messages, cancellation and terminal failure without losing partial-result semantics.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
