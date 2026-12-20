---
name: specialist-sqlite-backup-validation
description: "Validate a SQLite backup as a restorable artifact rather than an arbitrary database-file copy."
license: MIT
---

# Sqlite Backup Validation

## Activation
- Use when an owned SQLite database needs a checked backup or recovery path.
- Do not use for certifying a copied live file without consistency evidence.

## Procedure
1. Identify the source database, provider, active journal mode and concurrent-writer assumptions. Choose the supported online backup mechanism or an explicitly quiesced snapshot path rather than assuming a pathname copy captures a consistent state.
2. Create the backup in a new owned namespace and retain source/target identities and completion evidence. Distinguish database contents from external files or application effects that are not included.
3. Open a disposable restore using the actual supported runtime and verify schema, integrity, foreign keys and application-level invariants. Include a corrupt or incomplete backup and reject it before any existing target is replaced.
4. Exercise backup under the intended reader/writer condition and document recovery ownership. A successful integrity check does not prove every business record or external effect was retained, so report those acceptance boundaries explicitly. Preserve a known working source during the drill.

## Acceptance
- A produced backup opens in a new namespace and meets declared database/application invariants.
- Corrupt or incomplete artifacts are rejected without overwriting existing user data.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
