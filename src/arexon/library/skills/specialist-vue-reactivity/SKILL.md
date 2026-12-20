---
name: specialist-vue-reactivity
description: "Preserve Vue reactivity across state transformations. Use when Vue reactive objects, refs, computed values or watchers behave incorrectly."
license: MIT
---

# Preserve Vue reactivity across state transformations

## Activation

Use when Vue reactive objects, refs, computed values or watchers behave incorrectly. Do not use for adding a state library when local reactive ownership already fits.

## Procedure

1. Identify which values are refs, reactive proxies or plain objects at the actual call boundary. Trace destructuring and replacement that may disconnect a consumer from the original reactive source.

2. Use computed values for derivation and watchers for necessary external synchronization. Avoid a pair of watchers that writes derived state back and forth without a single authoritative value.

3. Keep watcher cleanup and asynchronous completion aligned with source changes. Prevent an earlier request from applying results after the watched input identifies a different operation.

4. Exercise nested mutation, whole-object replacement and component unmount through the relevant Vue seam. Check rendered behavior and cleaned subscriptions rather than only testing the value immediately after assignment.

## Variant and failure path

A destructured property can stop tracking its proxy even while the original object remains reactive. Use the project supported ref-preserving extraction or access the property through its owner, and test subsequent replacement.

## Acceptance

- State updates remain observable after the transformations the component actually performs.
- Watcher lifecycle tests prevent stale completion and unnecessary feedback loops.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
