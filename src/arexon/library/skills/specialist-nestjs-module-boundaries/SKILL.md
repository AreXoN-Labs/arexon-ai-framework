---
name: specialist-nestjs-module-boundaries
description: "Keep NestJS providers and module exports intentional. Use when NestJS services change dependency injection, modules or request-scoped providers."
license: MIT
---

# Keep NestJS providers and module exports intentional

## Activation

Use when NestJS services change dependency injection, modules or request-scoped providers. Do not use for turning ordinary helpers into providers without an injection or lifecycle need.

## Procedure

1. Locate the module that owns each provider and which consumers require it. Distinguish imports, providers and exports so a dependency is not accidentally available only through global registration.

2. Inspect injection tokens and scope propagation. Keep per-request mutable data out of singleton providers and avoid new duplicate provider instances when a shared instance is required.

3. Resolve circular dependencies by checking responsibility boundaries before adding forward references. If a cycle is genuinely required, document initialization and optional-availability behavior explicitly.

4. Compile the focused testing module and execute a representative request or service operation. Include a missing provider and a failing dependency so construction and runtime errors remain distinguishable.

## Variant and failure path

A test that manually constructs a service bypasses module export and injection behavior. Retain that unit test if useful, but add one container-level check for the module boundary actually changed.

## Acceptance

- The owning module exports exactly the providers its consumers need.
- Container-level checks expose missing tokens and scope mistakes without relying on broad global test modules.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
