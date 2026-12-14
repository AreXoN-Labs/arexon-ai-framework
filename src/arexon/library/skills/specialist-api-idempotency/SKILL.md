---
name: specialist-api-idempotency
description: "Reconcile repeated API operations by identity. Use when an API accepts retries for operations with externally visible effects."
license: MIT
---

# Reconcile repeated API operations by identity

## Activation

Use when an API accepts retries for operations with externally visible effects. Do not use for assuming identical request bodies alone make every operation safe to repeat.

## Procedure

1. Define the operation identity, caller scope and request fingerprint that an idempotency key binds. Decide which response states are reusable and how long the binding remains valid.

2. Check the existing operation state before starting effects. Distinguish first submission, compatible repeat, conflicting payload and operation still in progress rather than mapping all repeats to success.

3. Keep effect execution and recorded outcome aligned with the actual persistence mechanism. If a failure leaves effect state unknown, expose reconciliation rather than executing the operation again automatically.

4. Exercise concurrent duplicate submissions, a changed payload with the same key and failure between effect and result recording. Verify observable effects, not only duplicate response codes.

## Variant and failure path

A cached success response cannot establish exactly-once behavior when the effect and receipt are not coordinated. Document the uncertainty window and use a known external operation identifier if the downstream system provides one.

## Acceptance

- Compatible repeats do not create an additional effect in the qualified execution scope.
- Conflicting keys and uncertain in-progress outcomes remain explicit and cannot be relabeled as completed success.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
