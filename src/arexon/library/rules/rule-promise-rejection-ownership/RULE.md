---
name: rule-promise-rejection-ownership
description: "Assign an observer to each effect-bearing promise."
license: MIT
---

# Assign an observer to each effect-bearing promise.

## Activation

Apply when JavaScript starts asynchronous work without awaiting its result. Exclude deliberate detached work with an explicit longer-lived owner.

## Execution

Return or await promises whose completion determines the operation result. Detached work needs a named owner and failure-reporting path; adding void does not make rejection harmless or cancellation effective. Avoid success responses that race required asynchronous finalization.

## Verification

Inject a rejection after the caller resumes and verify it reaches the declared owner without an unhandled rejection or false completed result.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
