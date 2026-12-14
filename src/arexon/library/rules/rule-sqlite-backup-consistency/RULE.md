---
name: rule-sqlite-backup-consistency
description: "Use a supported SQLite backup boundary rather than an arbitrary live-file copy."
license: MIT
---

# Use a supported SQLite backup boundary rather than an arbitrary live-file copy.

## Activation

Apply when a SQLite snapshot supports a recovery claim. Exclude qualifying recovery from a copied main file name alone.

## Execution

Choose the existing backup mechanism that preserves the required committed state under the actual provider settings. Account for the relevant WAL and connection lifecycle without inventing consistency from file timestamps. Preserve an original backup destination and keep metadata-only scope distinct from whole-project recovery.

## Verification

Restore the exact permitted snapshot into a separate owned destination and inspect integrity plus required records when authorized.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
