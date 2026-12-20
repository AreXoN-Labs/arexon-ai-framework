---
name: specialist-angular-dependency-scopes
description: "Control Angular provider identity and lifetime. Use when Angular services change injection providers or component-level scopes."
license: MIT
---

# Control Angular provider identity and lifetime

## Activation

Use when Angular services change injection providers or component-level scopes. Do not use for moving providers merely to follow a stylistic preference.

## Procedure

1. Locate each provider registration and the injector that owns it. Determine whether consumers need one shared instance, one route-scoped instance or independent component instances.

2. Inspect tokens, factory dependencies and optional injection behavior. Keep per-view mutable state out of a root singleton unless that shared lifetime is part of the application requirement.

3. Check lazy-loaded boundaries and component provider overrides for duplicate instances. Preserve resource teardown when an owning injector or view is destroyed.

4. Construct representative parent, child and lazy-boundary consumers with the project testing setup. Observe instance identity and cleanup rather than inferring scope from a service decorator alone.

## Variant and failure path

Reproviding a shared service at a component can isolate state unintentionally while keeping injection successful. Include two consumers that should share updates and one that should remain independent under the declared design.

## Acceptance

- Instance identity matches the intended sharing boundary across tested injectors.
- Teardown and missing-provider behavior remain explicit without hidden global fallback instances.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
