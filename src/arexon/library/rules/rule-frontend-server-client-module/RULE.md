---
name: rule-frontend-server-client-module
description: "Keep server-only resources outside the supported client module graph."
license: MIT
---

# Keep server-only resources outside the supported client module graph.

## Activation

Apply when server-rendered frontend code crosses a client interaction boundary. Exclude assuming every component directive determines all render lifecycle behavior.

## Execution

Use the installed framework module rules and the narrowest necessary interactive boundary. Check transferred props for supported serialization and avoid importing server handles or heavy server-only dependencies into shipped client code. Preserve source access and authority at the server owner.

## Verification

Inspect the supported build and one navigation interaction when available; missing framework execution stays unqualified.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
