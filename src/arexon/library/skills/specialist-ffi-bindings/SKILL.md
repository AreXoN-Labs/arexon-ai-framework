---
name: specialist-ffi-bindings
description: "Bind foreign libraries with explicit type and lifetime rules. Use when language bindings call a C-compatible library through an FFI layer."
license: MIT
---

# Bind foreign libraries with explicit type and lifetime rules

## Activation

Use when language bindings call a C-compatible library through an FFI layer. Do not use for executing unverified binaries or inferring ABI layout from informal examples.

## Procedure

1. Inspect the exact supported headers or ABI declaration and the loaded library identity. Bind argument types, result types and calling conventions explicitly before calling into foreign code.

2. Define ownership for returned pointers, buffers and callback handles. Keep referenced host objects alive for the entire native use interval and pair allocations with the library correct release function.

3. Translate errors at the boundary without allowing a host exception to unwind through a native callback. Check thread affinity and runtime-lock requirements for callbacks invoked outside the original calling thread.

4. Exercise empty input, failure results and callback teardown using the approved native artifact when available. Label declaration-only or mock tests separately from a real loaded-library qualification.

## Variant and failure path

A native function may retain a supplied buffer after returning. Copy or pin storage according to the documented lifetime, and test delayed use rather than relying on a synchronous happy-path call.

## Acceptance

- Declared types and ownership match the qualified ABI rather than platform-size guesses.
- Callbacks and buffers remain valid until native release, and unavailable native execution stays explicitly untested.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
