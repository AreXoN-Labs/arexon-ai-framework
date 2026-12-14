---
name: specialist-go-context-cancellation
description: "Propagate Go cancellation and deadlines. Use when Go request chains or goroutines receive contexts and perform cancellable work."
license: MIT
---

# Propagate Go cancellation and deadlines

## Activation

Use when Go request chains or goroutines receive contexts and perform cancellable work. Do not use for using context as a general dependency container or persistent state store.

## Procedure

1. Follow the request context from entry point to each blocking operation. Identify deadlines introduced locally and preserve a shorter upstream deadline rather than accidentally extending it.

2. Pass context explicitly using the established API shape. Release cancellation functions promptly and keep request-scoped values limited to information needed across that request boundary.

3. Make goroutine sends and receives responsive to cancellation. Decide how already completed work is reported when cancellation arrives, instead of treating every cancellation as proof of no effects.

4. Test cancellation before work, during a blocking operation and after a result becomes available. Check both returned errors and goroutine completion using explicit synchronization rather than arbitrary sleeps.

## Variant and failure path

A helper that substitutes context.Background can sever cancellation silently. Use a longer-lived context only for genuinely independent work with an owner, deadline and observable completion path.

## Acceptance

- A cancelled parent stops owned pending work without leaking blocked goroutines.
- Deadline and partial-result behavior are explicit and tested across the relevant call chain.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
