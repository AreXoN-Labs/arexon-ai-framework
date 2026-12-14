---
name: procedure-incident-triage
description: "Stabilize a reported incident without losing evidence. Use for a real failure needing bounded diagnosis and a safe next action."
license: MIT
---

# Stabilize a reported incident without losing evidence

## Activation

Use for a real failure needing bounded diagnosis and a safe next action. Do not restart services, delete artifacts or widen permissions merely to make the symptom disappear. Blueprint only; current authority still applies.

## Procedure

1. Record the observable impact, affected resource and first known failure. Distinguish current observation from historical logs and preserve relevant evidence before any authorized corrective action.

2. Identify the smallest safe reproduction or inspection that discriminates likely causes. Separate configuration, application, platform and access failures instead of choosing a cause from the error wording alone.

3. Contain only the affected scope using existing supported controls and current authority. Continue independent safe work while a specific dependency remains unavailable.

4. If a corrective action is authorized, apply one evidence-based change and observe its result. After repeated failure, require a new observation before another attempt of the same approach.

5. Close with known state, uncertainty and exact next responsibility. Keep unknown external effects unresolved until independently observed rather than presenting a restart as proof of recovery.

## Acceptance

- The reported cause is supported by a distinguishing observation or explicitly remains unestablished.
- Evidence and unaffected work survive triage, with no undocumented replay or broadened authority.

Keep phase inputs, artifact IDs and observed outcomes in the existing task record. Block only dependent work.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; execution and qualification remain separate.
