---
name: specialist-laravel-request-lifecycle
description: "Keep Laravel request and service lifetimes correct. Use when Laravel routes, FormRequests, container bindings or middleware change."
license: MIT
---

# Keep Laravel request and service lifetimes correct

## Activation

Use when Laravel routes, FormRequests, container bindings or middleware change. Do not use for changing deployment services or replacing the application framework.

## Procedure

1. Trace routing, middleware, validation and controller execution in their actual order. Identify which inputs have been normalized or validated before the domain operation receives them.

2. Inspect container bindings for singleton versus scoped state. Keep request-specific values out of long-lived instances, especially when the application uses persistent worker processes rather than a fresh process per request.

3. Preserve exception rendering and response serialization at their existing boundaries. Avoid returning a successful response before required transaction or response construction work has actually completed.

4. Exercise invalid input, authorization supplied by the existing application and a domain failure through the request test seam. Use the configured service bindings so tests can expose lifecycle mistakes.

## Variant and failure path

A persistent worker can retain mutable service fields across requests. Run two requests with different controlled values and check that the second response cannot inherit the first request context.

## Acceptance

- Request tests demonstrate validation, response shape and expected failure behavior.
- Repeated-request checks preserve per-request ownership under the lifecycle mode the project actually supports.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
