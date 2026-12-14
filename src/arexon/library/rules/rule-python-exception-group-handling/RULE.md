---
name: rule-python-exception-group-handling
description: "Handle concurrent Python failures without discarding unmatched errors."
license: MIT
---

# Handle concurrent Python failures without discarding unmatched errors.

## Activation

Apply when structured concurrent work can raise grouped exceptions. Exclude a single synchronous exception without grouped semantics.

## Execution

Use the supported exception-group mechanism when handling only selected child failures. Preserve unmatched failures and cancellation semantics instead of flattening everything to the first message or broadly swallowing a group after one recoverable member.

## Verification

Exercise two distinct child failures and verify handling one leaves the other observable; distinguish an executed concurrent test from a manually constructed group fixture.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
