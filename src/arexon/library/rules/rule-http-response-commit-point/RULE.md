---
name: rule-http-response-commit-point
description: "Check required failure conditions before committing HTTP success headers."
license: MIT
---

# Check required failure conditions before committing HTTP success headers.

## Activation

Apply when a handler can fail after partially writing a response. Exclude buffering an intentionally streaming response without a need.

## Execution

Identify the point status and headers become committed in the actual server API. Validate what can be checked beforehand and define an explicit stream-terminal failure contract for later errors. Do not write a second success or error document into an already committed incompatible body.

## Verification

Inject a failure before and after commitment and inspect actual status, body framing and client-visible completion.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
