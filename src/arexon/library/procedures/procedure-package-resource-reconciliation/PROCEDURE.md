---
name: procedure-package-resource-reconciliation
description: "Reconcile missing packaged resources from source to actual consumer."
license: MIT
---

# Reconcile missing packaged resources from source to actual consumer.

## Activation

Use when an installed artifact cannot read a resource present in the checkout. Exclude rebuilding a working interpreter or publishing a replacement automatically. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Pin the failing artifact and the exact missing resource path. Separate build inclusion, installed location and the consumer's resource-access assumptions before changing package metadata.

2. Inspect the existing closed payload recipe and archive contents. Fix the owning inclusion or supported resource API, preserving unrelated files and required notices instead of copying the whole repository into the package.

3. Build only when the changed source requires a new candidate and that build is authorized. Exercise the real supported consumer outside the source tree, including the absent-resource failure path.

4. Compare source, archive and installed bytes for the affected resource and retain the artifact digest. If installation cannot run, report archive inspection separately rather than treating repository import success as qualification.

## Acceptance

- The resource is shipped and consumed through the supported installed path.
- Source, archive and installed evidence bind to the same candidate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
