---
name: specialist-api-error-contracts
description: "Expose stable machine-readable API failures. Use when API clients need structured error categories and partial-result semantics."
license: MIT
---

# Expose stable machine-readable API failures

## Activation

Use when API clients need structured error categories and partial-result semantics. Do not use for leaking internal exception details or replacing useful typed failures with prose.

## Procedure

1. Identify recovery decisions clients must make for invalid input, missing resources, conflicts and temporary unavailability. Define stable machine-readable categories independently of user-facing wording.

2. Map errors at the transport boundary while retaining safe correlation information for diagnostics. Keep status, category and body consistent so clients do not need to guess which field is authoritative.

3. Define whether a failure can include completed partial work or a resumable operation identifier. Do not imply that every non-success response proves no mutation happened.

4. Exercise malformed requests, domain rejection and unexpected downstream failure through the actual API adapter. Verify that serialization failure itself cannot accidentally produce a normal success response.

## Variant and failure path

A gateway or proxy may replace an application error body. Clients must still distinguish an unrecognized response from a valid empty result; preserve the transport evidence without fabricating an application category.

## Acceptance

- Clients can make the documented recovery choice using stable fields rather than parsing messages.
- Partial effects and unrecognized transport failures remain visible in adapter-level tests.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
