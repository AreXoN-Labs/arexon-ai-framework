---
name: rule-configuration-single-resolution
description: "Resolve effective configuration once at the owning boundary."
license: MIT
---

# Resolve effective configuration once at the owning boundary.

## Activation

Apply when helpers independently rediscover defaults and overrides. Exclude requiring a new configuration framework.

## Execution

Pass an explicit resolved configuration into the relevant operation rather than reading multiple mutable global sources midway. Preserve provenance and precedence from the existing resolver. A reread during execution can combine fields from different revisions even when each individual source parses correctly.

## Verification

Change a controlled source between phases and verify one operation uses its declared coherent configuration or reports drift.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
