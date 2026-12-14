---
name: template-runtime-artifact-inventory
description: "Inventory the runtime components actually shipped with an artifact."
license: MIT
---

# Inventory the runtime components actually shipped with an artifact.

## Activation

Use when a candidate's distributable runtime and notices need reconciliation. Exclude classifying every operating-system process image as shipped payload. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- artifact: {digest, target_platform, runtime_version, package_recipe}.
- components: [{name, exact_version, provider, shipped_path, license_evidence, required_notice, qualification}].
- exclusions: {build_only, test_only, system_supplied, unresolved_origin, source_obligations}.

1. Derive the roster from actual packaged members and load evidence appropriate to the task. Separate a dynamically used system library from a copied redistribution artifact rather than expanding obligations by assumption.

2. Record exact license and provenance evidence without interpreting a self-declared metadata field as publisher authentication. Retain missing rights or backport information only against the scope it actually affects. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The inventory matches the artifact rather than an unrelated development environment.
- Origin, runtime qualification and distribution obligations remain separate evidence axes.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
