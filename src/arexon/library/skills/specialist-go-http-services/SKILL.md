---
name: specialist-go-http-services
description: "Implement predictable Go HTTP handler lifecycles. Use when Go net/http handlers or clients change body, timeout or response behavior."
license: MIT
---

# Implement predictable Go HTTP handler lifecycles

## Activation

Use when Go net/http handlers or clients change body, timeout or response behavior. Do not use for redesigning service deployment or adding a web framework unnecessarily.

## Procedure

1. Identify request limits, response ownership and the point headers become committed. Validate inputs before writing success headers so later errors cannot silently retain an incorrect status.

2. Bound request-body reads and close owned response bodies. Distinguish draining for connection reuse from reading an unbounded payload solely to keep a connection alive.

3. Propagate request contexts and configure timeout behavior at the owning server or client layer. Avoid a new client or transport per request when the current shared owner is appropriate.

4. Exercise malformed input, client disconnect and a failure after partial output. Use HTTP-level tests to check status, headers and body rather than only testing the handler helper function.

## Variant and failure path

Streaming handlers cannot replace an already sent status with a later error response. Define an in-band terminal error or connection-close contract and test that clients cannot mistake a truncated stream for completion.

## Acceptance

- HTTP tests confirm status/header/body behavior and complete resource cleanup.
- Oversized input and interrupted output are distinguishable from valid empty or successful responses.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
