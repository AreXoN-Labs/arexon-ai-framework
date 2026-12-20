---
name: specialist-embedding-version-migration
description: "Move a vector index between embedding versions without mixed spaces or lost provenance."
license: MIT
---

# Embedding Version Migration

## Activation
- Use when a stored index changes model, dimensions or normalization.
- Do not use for query-wording changes that leave embedding representation unchanged.

## Procedure
1. Inventory embedding configuration, index schema, source corpus and access filters. Pin model/version and normalization; equal vector length does not establish compatible representation.
2. Build a separately identified candidate from exact source versions. Preserve chunk identities and lineage, and retain the working index while validating the replacement.
3. Evaluate the same held-out queries and mandatory-evidence requirements against both indexes. Include withdrawn sources, permission filters, empty results and deliberately mixed-version requests. Measure build resources separately from relevance.
4. Switch readers through a declared version binding and invalidate incompatible caches. Preserve a qualified rollback target and reconcile updates arriving during the build. Missing rights or required source versions block the affected migration rather than justify a mixed-space shortcut.

## Acceptance
- Readers reject incompatible index and embedding configuration versions.
- The candidate preserves source, access and deletion semantics on held-out queries.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
