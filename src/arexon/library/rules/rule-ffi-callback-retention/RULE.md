---
name: rule-ffi-callback-retention
description: "Retain host callback state until the foreign owner releases it."
license: MIT
---

# Retain host callback state until the foreign owner releases it.

## Activation

Apply when a foreign library stores a callback beyond the initiating call. Exclude assuming a synchronous registration call ends callback lifetime.

## Execution

Keep callback objects, captured buffers and owning runtime state alive for the actual native retention period. Unregister through the supported lifecycle and handle callbacks racing teardown. Do not let host exceptions unwind through foreign frames or claim thread safety without the native contract.

## Verification

Use an available qualified host or explicit fixture to invoke after registration returns and around teardown; label native execution not performed.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
