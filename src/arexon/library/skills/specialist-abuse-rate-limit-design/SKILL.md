---
name: specialist-abuse-rate-limit-design
description: "Design bounded abuse controls with explicit identity, fairness and failure semantics."
license: MIT
---

# Abuse Rate Limit Design

## Activation
- Use when a public or shared service needs protection from excessive request patterns.
- Do not use for using a rate limiter as a substitute for authorization or input bounds.

## Procedure
1. Define the protected resource, legitimate workload and identity available at enforcement. Distinguish authenticated users, tenant budgets and untrusted network headers; an attacker-controlled identifier cannot safely allocate unlimited independent quotas.
2. Choose the relevant burst and sustained dimensions and state their consistency boundary. Include expensive rejected requests, background retries and child operations when they consume the protected resource.
3. Test boundary bursts, shared addresses, distributed instances and unavailable limiter state using controlled fixtures. Verify the response and retry guidance without creating a synchronized retry storm or starving unrelated legitimate tenants.
4. Measure rejection, latency and resource use under representative load. Preserve the existing authorization checks and expose any fail-open/fail-closed tradeoff in the actual deployment. Do not impose an arbitrary global threshold unrelated to observed capacity, or claim that a local in-memory counter limits all external traffic.

## Acceptance
- Declared burst/sustained fixtures exercise identity scope, fairness and bounded resource use.
- State failure and retry behavior remain explicit without weakening authorization or hiding rejected workload.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
