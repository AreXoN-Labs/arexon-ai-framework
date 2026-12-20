---
name: procedure-guidance-import-batch
description: "Import a bounded guidance closure while preserving project files."
license: MIT
---

# Import a bounded guidance closure while preserving project files.

## Activation

Use explicitly when a caller explicitly selects bundled guidance for one project. Do not use for activating every library entry or launching its named agents automatically. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Inspect the current library metadata and selected IDs, then materialize their validated dependency closure. SkillLibrary.import_changes and PackedLibrary reuse the existing contract in src/arexon/library; confirm which format is actually installed.

2. Acquire the current project catalog and exact existing guidance bytes through the admitted project reader. Conflicting IDs, paths or user edits require an explicit resolution rather than an implicit library update.

3. Keep each import within the existing maximum of32 returned changes, including the catalog. Pass returned paths as publication_order to OwnedChanges so bodies publish before the catalog that references them.

4. Verify imported frames and repeat the unchanged import to confirm idempotency where appropriate. Preserve unrelated project rules and report selected instruction guidance separately from actual agent execution or client use.

## Acceptance

- The imported closure is complete within the bounded publication contract.
- User edits and unrelated project guidance are preserved.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
