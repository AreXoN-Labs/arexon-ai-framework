---
name: rule-go-http-drain-bound
description: "Bound Go HTTP response draining independently from connection reuse."
license: MIT
---

# Bound Go HTTP response draining independently from connection reuse.

## Activation

Apply when a Go client closes or drains rejected responses. Exclude reading arbitrary error bodies solely to reuse a connection.

## Execution

Close every owned response body, but do not drain an unbounded or stalled stream to preserve pooling. Use the existing explicit bound and deadline policy, and report when reuse is sacrificed. Keep diagnostic body samples bounded and sensitive payloads out of logs.

## Verification

Test an oversized or nonterminating owned response seam and verify cleanup finishes under the configured cancellation or read limit.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
