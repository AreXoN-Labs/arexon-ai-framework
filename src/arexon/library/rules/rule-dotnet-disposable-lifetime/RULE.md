---
name: rule-dotnet-disposable-lifetime
description: "Keep IDisposable ownership outside returned deferred execution."
license: MIT
---

# Keep IDisposable ownership outside returned deferred execution.

## Activation

Apply when C# returns lazy work backed by a disposable resource. Exclude eagerly materialized data detached from its source.

## Execution

Inspect when enumeration actually occurs. A using scope can dispose a resource before the returned iterator consumes it; move ownership into the iterator or materialize within a justified bound. Preserve whether the caller or callee owns externally supplied disposable values.

## Verification

Enumerate after the creator returns, then stop early; the resource must stay valid during use and close at the correct owner boundary.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
