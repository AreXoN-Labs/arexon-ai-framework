---
name: workflow-package-resource-delivery
description: "Restore an installed package's missing data resource with exact-artifact evidence."
license: MIT
---

# Restore an installed package's missing data resource with exact-artifact evidence.

## Activation

Use when a user path fails because package data is missing or read from the checkout. Exclude copying the repository into a distribution or rebuilding the interpreter. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Identify the exact failing candidate, resource and consumer path. Distinguish source presence, archive inclusion and supported installed-resource access before changing package metadata or adding files.

2. Correct the owning build recipe or resource API with minimal payload. Preserve notices and keep test-only or build-only components outside the actual shipped inventory.

3. Build an authorized fresh candidate only when needed. Inspect its archive and exercise the consumer outside the source directory through the supported entry point, retaining meaningful missing-resource and conflict diagnostics.

4. Have an independent reviewer reconcile required bytes and evidence against the same candidate digest. Return the repaired candidate or precise unavailable prerequisite without publishing, replacing the reference runtime or qualifying unexecuted platforms automatically.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- The resource is shipped and consumed through the candidate's supported path.
- Source, archive and installed claims remain distinct and digest-bound.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
