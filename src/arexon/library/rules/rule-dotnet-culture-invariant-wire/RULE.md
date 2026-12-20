---
name: rule-dotnet-culture-invariant-wire
description: "Keep machine-readable .NET values independent of UI culture."
license: MIT
---

# Keep machine-readable .NET values independent of UI culture.

## Activation

Apply when C# formats numbers or dates for a wire or persistence contract. Exclude human-facing localized display.

## Execution

Use the serializer or explicit culture required by the machine contract. Do not let the current thread culture choose decimal separators or date ordering in saved records. Keep localized presentation separate so correcting the wire format does not erase the user display preferences.

## Verification

Serialize the same supported values under two cultures and verify equivalent contract bytes or values, while testing localized UI output separately.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
