---
name: specialist-flask-app-factories
description: "Isolate Flask application construction and request state. Use when Flask applications use factories, blueprints or extension initialization."
license: MIT
---

# Isolate Flask application construction and request state

## Activation

Use when Flask applications use factories, blueprints or extension initialization. Do not use for rewriting an application solely to follow a factory pattern.

## Procedure

1. Inspect how configuration and extensions are bound to each app instance. Separate import-time declarations from initialization that requires a concrete application or request context.

2. Keep request data in the owning request context rather than module globals. Verify extension initialization can support the application instances used by tests without leaking state across them.

3. Register blueprints and error handlers deterministically during construction. Avoid registering routes after requests have begun or depending on import order to choose which handler wins.

4. Create two application instances with distinct controlled configuration and exercise the same route. Include an error path and teardown behavior to expose context leakage and shared mutable extension state.

## Variant and failure path

An app-context resource may outlive one request when tests hold the context open. Match cleanup to the resource actual owner and test request teardown separately from application-context teardown.

## Acceptance

- Independent app instances retain their own configuration and request-scoped data.
- Route registration, exception mapping and teardown behavior are observable through actual Flask requests.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
