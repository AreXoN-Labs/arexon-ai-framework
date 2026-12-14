---
name: specialist-rust-ownership
description: "Resolve Rust ownership at resource boundaries. Use when Rust borrowing, moves or lifetimes block a concrete implementation."
license: MIT
---

# Resolve Rust ownership at resource boundaries

## Activation

Use when Rust borrowing, moves or lifetimes block a concrete implementation. Do not use for replacing safe code with unsafe solely to satisfy the borrow checker.

## Procedure

1. Identify the actual owner and every borrow spanning a mutation or return. Separate data lifetime requirements from temporary implementation choices that unnecessarily keep a borrow alive.

2. Narrow borrow scopes and split disjoint state where appropriate. Prefer moving an owned value or returning a borrowed view according to the caller contract, rather than cloning indiscriminately.

3. Check destructor behavior on early returns and partially initialized structures. Ensure ownership transfer has one clear completion point so a resource is neither leaked nor released twice.

4. Compile the supported feature set and add a behavioral case for the ownership-sensitive path. Use compile-fail checks only when the project already maintains a suitable contract-testing mechanism.

## Variant and failure path

A self-referential structure may indicate that stable indices or owned handles fit the domain better. Consider that alternative before pinning or unsafe code, and preserve the original identity semantics.

## Acceptance

- The implementation compiles without broad lifetime extensions or unnecessary shared ownership.
- Success and failure paths retain the intended resource lifetime and externally visible identity.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
