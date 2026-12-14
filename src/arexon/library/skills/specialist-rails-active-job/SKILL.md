---
name: specialist-rails-active-job
description: "Make Rails background jobs repeatable and observable. Use when Rails Active Job handlers enqueue, retry or discard application work."
license: MIT
---

# Make Rails background jobs repeatable and observable

## Activation

Use when Rails Active Job handlers enqueue, retry or discard application work. Do not use for introducing a queue backend or changing production workers without authorization.

## Procedure

1. Define the job input identity and the state it expects when execution begins. Prefer stable identifiers to serializing mutable objects whose state may change before a worker reads them.

2. Choose enqueue timing relative to the owning transaction. A job that depends on committed data should not run against an uncommitted record or imply that enqueue success proves execution success.

3. Classify retryable failures and bound retries through the existing adapter policy. Make repeated execution safe or explicitly reconcile an uncertain prior effect before attempting work again.

4. Exercise missing records, duplicate delivery and failure after partial work. Distinguish inline test-adapter behavior from real queue execution and record which adapter was actually tested.

## Variant and failure path

Discarding a deserialization failure can hide an incorrectly ordered enqueue or deleted record. Confirm the intended lifecycle and expose a meaningful outcome rather than treating every discarded job as successful work.

## Acceptance

- Repeated job delivery preserves the declared effect semantics and records failure clearly.
- Enqueue, execution and adapter qualification are separate observable outcomes, with transaction ordering tested where relevant.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
