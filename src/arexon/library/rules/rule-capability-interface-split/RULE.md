---
name: rule-capability-interface-split
description: "Expose unavailable capabilities instead of fake interface implementations."
license: MIT
---

# Expose unavailable capabilities instead of fake interface implementations.

## Activation

Apply when some providers cannot implement a newly required operation. Exclude splitting interfaces without a real optional capability.

## Execution

Use a separate capability or explicit unavailable result when providers differ materially. Do not satisfy a common interface with a no-op that reports successful completion, or strengthen every provider dependency for one optional feature. Preserve existing minimal callers.

## Verification

Run a provider without the capability and verify it rejects explicitly without fallback effects or false success.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
