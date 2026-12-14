---
name: rule-kotlin-cold-flow-collection
description: "Account for repeated execution when collecting a cold Kotlin Flow."
license: MIT
---

# Account for repeated execution when collecting a cold Kotlin Flow.

## Activation

Apply when several consumers collect a flow that performs work. Exclude sharing every flow without a lifecycle requirement.

## Execution

Identify whether each collection starts fresh work. Use an explicitly owned sharing mechanism only when consumers should share one producer, with its start/stop and replay behavior defined. Do not infer one network request from one Flow variable appearing in source.

## Verification

Count producer starts under two collectors and cancellation; the observed lifetime and replay must match the declared contract.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
