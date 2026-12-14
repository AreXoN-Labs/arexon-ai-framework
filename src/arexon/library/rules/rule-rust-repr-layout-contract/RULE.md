---
name: rule-rust-repr-layout-contract
description: "Use a declared representation for Rust foreign layouts."
license: MIT
---

# Use a declared representation for Rust foreign layouts.

## Activation

Apply when Rust types cross an ABI or serialized memory-layout boundary. Exclude assuming an ordinary Rust struct has a stable foreign layout.

## Execution

Choose the representation required by the supported interface and inspect padding, discriminants and ownership. Do not reinterpret arbitrary bytes as a valid enum or reference merely because size matches. Separate a wire parser from native in-memory representation.

## Verification

Compare layout and invalid-value handling through a supported boundary fixture; a same-language round trip alone does not qualify every foreign compiler or architecture.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
