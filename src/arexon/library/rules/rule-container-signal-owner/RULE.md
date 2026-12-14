---
name: rule-container-signal-owner
description: "Keep container shutdown signals reaching the actual workload owner."
license: MIT
---

# Keep container shutdown signals reaching the actual workload owner.

## Activation

Apply when a container entry point adds a shell wrapper or child process. Exclude installing a container engine merely to test source instructions.

## Execution

Inspect the existing entry-point form and process ownership. Forward signals or use the supported direct-execution pattern so the workload can perform its bounded graceful shutdown. Do not equate container termination with completed application cleanup or rollback of external effects.

## Verification

Exercise cancellation in the approved container seam when available and observe the child lifecycle; source review cannot certify native signal delivery.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
