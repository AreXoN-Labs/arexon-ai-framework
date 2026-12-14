---
name: specialist-swift-concurrency
description: "Preserve Swift actor isolation and task ownership. Use when Swift async functions, actors or task groups cross isolation boundaries."
license: MIT
---

# Preserve Swift actor isolation and task ownership

## Activation

Use when Swift async functions, actors or task groups cross isolation boundaries. Do not use for using detached tasks solely to silence isolation diagnostics.

## Procedure

1. Identify the actor or executor expected at each entry point. Keep UI updates on their declared isolation boundary and distinguish a synchronous actor-isolated call from crossing an asynchronous boundary.

2. Inspect values crossing task or actor boundaries for valid ownership and sendability under the project language mode. Avoid unchecked conformance unless its synchronization invariant can be stated and tested.

3. Keep child tasks under an owner that observes their result and cancellation. Limit detached tasks to genuinely independent work with an explicit lifetime and result path.

4. Exercise cancellation, actor reentrancy across an await and a failed child operation. Check domain invariants after suspension because another task may have changed actor state before execution resumes.

## Variant and failure path

Actor isolation prevents simultaneous unsynchronized access, not logical reentrancy bugs. Capture an operation identity or revalidate state after await when a newer operation can supersede the earlier request.

## Acceptance

- Isolation checks compile under the supported language mode without broad diagnostic suppression.
- Reentrancy and cancellation tests prevent older completions from violating current actor state.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
