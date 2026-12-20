---
name: rule-server-authorization-boundary
description: "Enforce authorization at the effect-owning server boundary."
license: MIT
---

# Enforce authorization at the effect-owning server boundary.

## Activation

Apply when a client-visible control is used to restrict a protected action. Exclude adding an unrelated permission system to trusted local helpers.

## Execution

Keep UI affordances helpful but do not rely on a hidden button or client-provided role to authorize a server effect. Validate the existing actor/action/resource scope where the effect is owned. Preserve explicit denial before calling the protected service.

## Verification

Bypass the UI in an owned request fixture and verify the server rejects an unauthorized operation without changing the resource.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
