---
name: rule-unsupported-capability-failclosed
description: "Reject unavailable protective capabilities instead of silently weakening them."
license: MIT
---

# Reject unavailable protective capabilities instead of silently weakening them.

## Activation

Apply when an operation needs a security capability the current provider lacks. Exclude blocking unrelated functionality that has no dependency on that capability.

## Execution

Identify the capability actually required by this operation. If the provider cannot supply it, return unavailable for the dependent path rather than substituting a weaker claim. Preserve ordinary authorized work that does not require the missing capability; do not invent a global qualification hold.

## Verification

Use a provider fixture lacking the capability and check that only its dependent operation is rejected without fallback effects.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
