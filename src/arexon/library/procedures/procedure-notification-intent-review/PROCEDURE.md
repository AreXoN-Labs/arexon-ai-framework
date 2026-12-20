---
name: procedure-notification-intent-review
description: "Prepare and reconcile notification intent without inventing delivery."
license: MIT
---

# Prepare and reconcile notification intent without inventing delivery.

## Activation

Use explicitly when an explicitly authorized host integrates a notification connector. Do not use for sending real messages merely because a guidance item was selected. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Use NotificationOutbox in src/arexon/workflows/automation.py as a metadata-only seam. Bind target ID, message digest and idempotency key to the exact scoped intent; do not put credential or full-message payloads into the descriptor.

2. Supply the live TrustedAdmissionHost ticket required by the API. This semantic ticket is not a platform publication grant; actual sending still needs separately authorized connector and platform access.

3. Keep the connector disabled until that actual integration is approved. A dispatch attempt or callback return does not prove recipient delivery, and uncertain attempts must not be automatically repeated under a fresh identity.

4. Record a genuine host acknowledgment with its receipt digest when available. Preserve delivery UNKNOWN or NOT_QUALIFIED according to observed evidence, and report preparation, dispatch and acknowledgment as different outcomes.

## Acceptance

- Intent and idempotency remain bound to the exact target and descriptor.
- Transport acknowledgment is never substituted for proven recipient delivery.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
