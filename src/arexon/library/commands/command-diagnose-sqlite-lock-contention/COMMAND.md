---
name: command-diagnose-sqlite-lock-contention
description: "Locate SQLite contention before changing busy-timeout settings."
license: MIT
---

# Locate SQLite contention before changing busy-timeout settings.

## Activation

Use when SQLite WAL readers, writers or checkpoints exhibit lock pressure. Exclude switching providers or rebuilding the runtime without an evidenced need.

## Preparation

Prepare the task context with `./arexon command command-diagnose-sqlite-lock-contention "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the actual provider, source ID and relevant connection settings. Reproduce the contention using bounded owned test data where authorized.

2. Trace transaction lifetime, active cursors and checkpoint progress. Distinguish long readers from competing writers and avoid treating a longer timeout as the underlying repair.

3. Test the smallest ownership or transaction-scope fix and observe failure behavior. Report current provider evidence separately from untested platforms and future distributions.

## Acceptance

- The contention explanation identifies a measured transaction or checkpoint boundary.
- The fix preserves data integrity and bounded failure behavior.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
