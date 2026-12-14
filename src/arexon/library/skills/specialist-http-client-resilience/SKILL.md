---
name: specialist-http-client-resilience
description: "Bound HTTP client retries and failure handling. Use when an HTTP client needs timeouts, retry rules or partial-response handling."
license: MIT
---

# Bound HTTP client retries and failure handling

## Activation

Use when an HTTP client needs timeouts, retry rules or partial-response handling. Do not use for adding retries to arbitrary effects without understanding server semantics.

## Procedure

1. Classify connection failure, timeout, response status and invalid response body separately. Determine whether the caller knows the request was not processed or whether its external effect remains uncertain.

2. Use the existing shared client and configure bounded deadlines, redirects and response limits at their owning layer. Close response bodies on every branch, including rejected statuses.

3. Retry only operations whose semantics and existing identifiers make repetition safe. Bound total attempts and elapsed time, honoring cancellation and server retry signals where the client contract supports them.

4. Exercise a lost response after server acceptance, a slow partial body and a non-retryable status. Record each attempt so a final success does not erase the cost or earlier failure.

## Variant and failure path

A read timeout after submission is not proof of no server effect. Reconcile using the operation identifier when available; otherwise surface uncertainty instead of automatically resending a potentially non-repeatable request.

## Acceptance

- Retry tests establish bounded attempts and preserve cancellation and operation identity.
- Failures distinguish known rejection from uncertain effects and release every owned response resource.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
