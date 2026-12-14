---
name: rule-rust-send-sync-evidence
description: "Justify cross-thread Rust sharing from actual contained state."
license: MIT
---

# Justify cross-thread Rust sharing from actual contained state.

## Activation

Apply when types cross threads or gain Send or Sync promises. Exclude unchecked trait implementations solely to satisfy a compiler bound.

## Execution

Inspect the state and foreign resources behind the type, including interior mutability. An unsafe Send or Sync implementation must state how all supported access remains valid across threads; wrapping a handle does not change the underlying library thread-affinity contract.

## Verification

Compile representative cross-thread callers and test the owning synchronization seam when available; leave foreign thread-safety assumptions explicitly unqualified.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
