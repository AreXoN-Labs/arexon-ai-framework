---
name: specialist-rest-resource-design
description: "Define observable REST resource behavior. Use when HTTP APIs need resource paths, methods or lifecycle semantics."
license: MIT
---

# Define observable REST resource behavior

## Activation

Use when HTTP APIs need resource paths, methods or lifecycle semantics. Do not use for renaming endpoints without a caller-visible resource or behavior change.

## Procedure

1. Identify the resource identity, supported state transitions and consumers that depend on the representation. Separate resource state from an action result that has no persistent identity.

2. Choose method and status semantics based on observable effects. Define whether creating, replacing and partially updating a representation have different preconditions and repeat-invocation behavior.

3. Preserve conditional-request behavior and concurrency signals where the existing API supports them. Treat a stale version differently from malformed input or a missing resource.

4. Exercise the HTTP interface with successful, conflicting and repeated requests. Check headers and response bodies together; matching a status code alone does not establish the resource transition happened.

## Variant and failure path

A delete may be repeatable while returning a different response for an already missing resource. Specify that distinction without confusing idempotent effects with identical response bytes or automatic permission to retry.

## Acceptance

- Method, status and representation tests establish each supported resource transition.
- Concurrent or stale updates cannot silently replace a newer representation under the declared API contract.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
