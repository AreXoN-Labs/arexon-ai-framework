---
name: rule-retained-versus-peak-memory
description: "Distinguish retained objects, allocation peaks and process memory."
license: MIT
---

# Distinguish retained objects, allocation peaks and process memory.

## Activation

Apply when a memory measurement is used to claim lower resource use. Exclude equating Python tracing with native or total RSS.

## Execution

Name the measurement source and lifetime boundary. A low post-operation retained size can conceal a large temporary peak, while a process RSS observation includes other allocations. Do not subtract incompatible scopes or reset another observer to obtain a cleaner number.

## Verification

Report the actual available peak and retained measures separately and keep unavailable native heap or process metrics unknown.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
