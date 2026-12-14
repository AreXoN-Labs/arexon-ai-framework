---
name: specialist-react-server-components
description: "Keep React server and client module boundaries intentional. Use when a React server-component stack separates server rendering from interactive client code."
license: MIT
---

# Keep React server and client module boundaries intentional

## Activation

Use when a React server-component stack separates server rendering from interactive client code. Do not use for ordinary client-only React applications without server-component support.

## Procedure

1. Inspect the installed framework and its actual server/client module rules. Identify which component needs browser interaction and which work can remain in the server-rendered portion.

2. Keep the client boundary as narrow as the interaction requires. Verify props crossing that boundary use supported serializable values rather than server handles, closures or arbitrary runtime objects.

3. Trace data loading and module imports through each boundary. Avoid accidentally pulling a large server-only dependency into the client graph or assuming server rendering implies persistent per-user state.

4. Exercise the supported build and a real navigation path in the approved environment. Distinguish initial server output, hydration and subsequent interaction when identifying the failing behavior.

## Variant and failure path

A client component can still participate in initial server rendering under a framework. Check actual lifecycle behavior rather than using a module directive as proof that browser globals are always available during render.

## Acceptance

- Client interactions work while server-only modules remain outside shipped client bundles.
- Boundary tests expose unsupported props and lifecycle assumptions; unavailable framework execution remains unqualified.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
