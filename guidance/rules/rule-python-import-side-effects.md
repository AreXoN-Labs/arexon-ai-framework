---
name: rule-python-import-side-effects
description: "Keep module import separate from application effects."
license: MIT
---

# Keep module import separate from application effects.

## Activation

Apply when a Python import opens services, mutates files or starts workers. Exclude required declarations and inert module constants.

## Execution

Move application effects to the explicit owning entry point. Importing a reusable module should not perform deployment, resolve user configuration globally or start background work merely to expose types. Preserve intentional initialization only under the existing documented lifecycle.

## Verification

Import the module with controlled effect counters or owned fixtures and verify no unintended write, connection or worker starts before explicit initialization.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
