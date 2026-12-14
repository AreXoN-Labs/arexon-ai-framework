---
name: specialist-fastapi-request-validation
description: "Keep FastAPI input and output contracts aligned. Use when FastAPI routes change request models, dependencies or response serialization."
license: MIT
---

# Keep FastAPI input and output contracts aligned

## Activation

Use when FastAPI routes change request models, dependencies or response serialization. Do not use for adding a framework-specific layer to a non-FastAPI application.

## Procedure

1. Inspect the installed FastAPI and validation-library conventions used by the project. Identify path, query and body inputs separately and preserve aliases and optional-field behavior expected by current clients.

2. Validate at the route boundary before invoking domain effects. Keep request-scoped dependency cleanup explicit, especially when a dependency yields an owned resource or a streaming response outlives handler construction.

3. Check response models against actual returned values. Avoid treating a generated OpenAPI document as proof that runtime serialization rejects or transforms values in the intended way.

4. Exercise malformed input, omitted fields, dependency failure and invalid handler output through the application test client. Include the real exception handler configuration rather than only invoking endpoint functions directly.

## Variant and failure path

Background tasks and streaming responses complete after the endpoint returns. Observe their cleanup and failure reporting through an appropriate test boundary; a returned response object does not establish completed delivery.

## Acceptance

- Route tests demonstrate validation before effects and the configured error response shape.
- Response serialization and dependency finalization are verified under both normal and failing execution.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
