---
name: rule-extension-contract-admission
description: "Admit an extension against the actual host contract."
license: MIT
---

# Admit an extension against the actual host contract.

## Activation

Apply when a plugin or extension declares capabilities and resource references. Exclude executing entry points merely to discover metadata.

## Execution

Validate the descriptor version, dependencies and declared resource kinds before handing anything to an executable host registry. Metadata describes needs; it cannot import arbitrary code or widen host permissions. Preserve source rights and unavailable capabilities as separate intake questions.

## Verification

Use malformed, unsupported-version and data-only descriptors to verify rejection before a callback registry lookup or effect.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
