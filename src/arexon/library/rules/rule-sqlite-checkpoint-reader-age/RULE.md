---
name: rule-sqlite-checkpoint-reader-age
description: "Inspect long-lived SQLite readers before forcing checkpoint changes."
license: MIT
---

# Inspect long-lived SQLite readers before forcing checkpoint changes.

## Activation

Apply when SQLite WAL growth or checkpoint delay needs explanation. Exclude repeatedly increasing timeouts or deleting WAL files.

## Execution

Observe actual transaction and cursor lifetimes using the qualified provider. A retained read snapshot can affect checkpoint progress even when writes complete. Fix the owning lifetime when it causes the issue, preserving required reader semantics rather than applying a blanket forced checkpoint.

## Verification

Use bounded owned data to compare checkpoint progress before and after releasing the relevant reader; report provider and execution scope.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
