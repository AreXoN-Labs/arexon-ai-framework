---
name: specialist-spring-boot-services
description: "Keep Spring service boundaries observable. Use when Spring Boot request handlers, service methods or bean wiring change."
license: MIT
---

# Keep Spring service boundaries observable

## Activation

Use when Spring Boot request handlers, service methods or bean wiring change. Do not use for reconfiguring infrastructure or adding starters unrelated to the requested service behavior.

## Procedure

1. Locate the request mapping, validation boundary and service operation. Distinguish container-managed beans from directly constructed objects so proxy behavior is not assumed where it cannot apply.

2. Inspect bean scopes and dependencies for accidental request state stored in singleton fields. Make configuration binding explicit and preserve startup failure for genuinely missing required settings.

3. Trace transactions, exception mapping and asynchronous boundaries through actual proxy entry points. A self-invoked annotated method may not receive the interception behavior expected from an external bean call.

4. Run a focused context or HTTP test with the project existing test slice. Include invalid input, a service failure and startup misconfiguration without replacing all meaningful behavior with mocks.

## Variant and failure path

Transactional or asynchronous annotations do not by themselves prove the intended boundary was crossed. Verify an observable rollback or scheduling effect using the approved test seam and report unavailable backing services separately.

## Acceptance

- Request tests verify validation, response mapping and service failure behavior.
- Bean creation and proxy-dependent behavior are exercised rather than inferred from annotations alone.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
