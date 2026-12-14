---
name: rule-dotnet-valuetask-consumption
description: "Consume ValueTask according to its actual reusable-task contract."
license: MIT
---

# Consume ValueTask according to its actual reusable-task contract.

## Activation

Apply when C# stores or awaits a ValueTask across multiple consumers. Exclude ordinary Task values documented as reusable.

## Execution

Do not assume every ValueTask can be awaited repeatedly or concurrently. Follow the producer contract and convert once to a Task where supported when multiple consumers need one result. Keep the conversion and resulting task under one owner rather than creating duplicate logical operations.

## Verification

Use a source-backed test double where available and exercise the intended consumer count; record unsupported patterns rather than relying only on an already-completed value.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
