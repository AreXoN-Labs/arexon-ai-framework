---
name: rule-python-contextvar-reset
description: "Reset request context using the matching ContextVar token."
license: MIT
---

# Reset request context using the matching ContextVar token.

## Activation

Apply when Python request or task code temporarily sets contextual state. Exclude using contextual storage as durable project state.

## Execution

Retain the token returned by the contextual set and reset it at the matching ownership boundary. Do not replace cleanup with an assumed default: nested callers may have different prior values. Keep propagated context distinct from authorization or stored truth.

## Verification

Exercise nested temporary values and a failing inner operation; the outer value must be restored and independent tasks must not inherit unintended state.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
