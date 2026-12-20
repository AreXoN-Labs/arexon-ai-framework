---
name: workflow-module-boundary-extraction
description: "Extract a misplaced responsibility without changing supported caller semantics."
license: MIT
---

# Extract a misplaced responsibility without changing supported caller semantics.

## Activation

Use when a demonstrated module dependency or ownership problem needs refactoring. Exclude speculative abstraction or a repository-wide rewrite. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Pin the responsibility, current callers and dependency direction that must change. State the invariant and compatibility promise before moving code so structural preferences do not replace the actual objective.

2. Map imports, shared state and initialization effects. Choose a narrow interface or adapter that resolves the observed problem without exposing incidental dependency types or creating a second state owner.

3. Perform the owned extraction while preserving concurrent edits. Test representative callers, failures and resource lifetime, including import ordering where state creation is involved; a compile-only check cannot establish all behavioral compatibility.

4. Review the final graph and public surface independently as required. Repair duplicate initialization or cycles at their cause and return any justified migration, preserving unsupported platform scope rather than equating shorter files with architectural improvement.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- The named dependency problem is resolved with unchanged promised behavior.
- Initialization, ownership and compatibility evidence match the final artifact.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
