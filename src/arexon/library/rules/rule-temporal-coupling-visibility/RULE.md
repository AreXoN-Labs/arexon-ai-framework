---
name: rule-temporal-coupling-visibility
description: "Make required initialization order part of an observable contract."
license: MIT
---

# Make required initialization order part of an observable contract.

## Activation

Apply when callers must invoke methods in an undocumented order. Exclude adding initialization stages to a value with no lifecycle.

## Execution

Represent the owning lifecycle explicitly or reject use before readiness at the public seam. Avoid methods that return plausible defaults until a hidden setup call happens. Preserve whether initialization can fail and whether a second initialization is safe or a conflict.

## Verification

Call the public operation before setup, after failed setup and after successful setup; outcomes must follow the documented lifecycle.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
