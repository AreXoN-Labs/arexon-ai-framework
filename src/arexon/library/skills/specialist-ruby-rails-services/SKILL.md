---
name: specialist-ruby-rails-services
description: "Keep Rails service operations explicit. Use when Rails business operations span models, callbacks and request handlers."
license: MIT
---

# Keep Rails service operations explicit

## Activation

Use when Rails business operations span models, callbacks and request handlers. Do not use for adding a service-object layer for simple model behavior without a concrete boundary.

## Procedure

1. Trace a request into model callbacks and external side effects. Identify the operation result and distinguish validation failure, missing records and unexpected exceptions before choosing a service interface.

2. Keep transaction ownership at the operation boundary that can decide success. Avoid hidden writes from getters or callbacks whose effects surprise callers and complicate retries.

3. Inspect loading and query behavior around associations used by the operation. Preserve model validations while making required dependencies explicit enough to exercise failure paths without a complete application boot.

4. Test valid and invalid operations through the same public service seam. Include a failing callback or downstream action and verify the returned result reflects any effects that already happened.

## Variant and failure path

An after-commit action can fail after database changes are durable. Report that distinction and use the existing retry or reconciliation mechanism rather than claiming the whole service rolled back.

## Acceptance

- Operation results distinguish invalid input from unexpected failure and durable partial effects.
- Targeted tests preserve validations and expose hidden callback writes or surprising repeated effects.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
