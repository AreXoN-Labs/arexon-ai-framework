---
name: specialist-cpp-resource-ownership
description: "Make C++ resource ownership exception-safe. Use when C++ code transfers pointers, handles or lifetime-sensitive views."
license: MIT
---

# Make C++ resource ownership exception-safe

## Activation

Use when C++ code transfers pointers, handles or lifetime-sensitive views. Do not use for introducing smart pointers without identifying the actual resource owner.

## Procedure

1. Identify owning and borrowed values, including string views, spans and callbacks that may outlive their source. Record where ownership transfers and which destructor must release the resource.

2. Use RAII wrappers with the correct deleter for non-memory resources. Prefer unique ownership when sharing is unnecessary and avoid creating multiple shared control blocks for the same raw pointer.

3. Check move operations, partially constructed objects and exception paths. Keep moved-from objects valid under the documented contract and ensure failure cannot release a resource still owned elsewhere.

4. Exercise early returns, thrown exceptions and container relocation using the existing test tools. Use available sanitizers only within the approved build setup and distinguish their scope from a proof of correctness.

## Variant and failure path

A returned view can dangle despite correct ownership inside the callee. Include a caller that stores the view across the relevant owner mutation or destruction boundary, or change the contract to return owned data.

## Acceptance

- Success, move and failure paths release each owned resource exactly once.
- Borrowed results cannot outlive their documented owner unnoticed, and tested lifetime limits are explicit.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
