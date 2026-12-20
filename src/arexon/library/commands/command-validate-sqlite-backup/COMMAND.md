---
name: command-validate-sqlite-backup
description: "Validate a SQLite backup as a restorable owned artifact."
license: MIT
---

# Validate a SQLite backup as a restorable owned artifact.

## Activation

Use when a SQLite backup will support a local recovery claim. Exclude copying arbitrary live database files and calling them verified.

## Preparation

Prepare the task context with `./arexon command command-validate-sqlite-backup "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify the exact source, supported backup mechanism and intended metadata or data scope. Use a fresh owned destination and preserve an existing user backup.

2. Create the snapshot only under current authorization and verify identity, integrity and the required consistency boundary. Retain the actual backup manifest or receipt.

3. Restore into a separate absent destination and inspect expected records when permitted. Distinguish backup verification from authority restoration, client resume and external-effect reconciliation.

## Acceptance

- The exact snapshot passes the declared integrity and restore checks.
- Unsupported recovery scope remains explicit rather than implied by file presence.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
