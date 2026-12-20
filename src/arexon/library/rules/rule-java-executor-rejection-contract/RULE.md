---
name: rule-java-executor-rejection-contract
description: "Expose Java executor rejection as unaccepted work."
license: MIT
---

# Expose Java executor rejection as unaccepted work.

## Activation

Apply when an executor can reject a submitted task. Exclude unbounded queues used to avoid choosing overload behavior.

## Execution

Use the project explicit overload policy and record whether work was accepted before returning a future or receipt. A discard policy cannot legitimately produce a promise that callers wait on forever. Preserve the difference between rejection, accepted failure and cancellation.

## Verification

Saturate a tiny owned executor and verify every submission either executes or returns its declared rejection, with no permanently pending phantom task.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
