---
name: specialist-sqlite-wal-contention
description: "Diagnose SQLite WAL contention using transaction lifetime, checkpoint progress and actual provider behavior."
license: MIT
---

# Sqlite Wal Contention

## Activation
- Use when an application using SQLite WAL has busy errors or growing retained WAL state.
- Do not use for assuming WAL provides unrestricted concurrent writes or a custom safe VFS.

## Procedure
1. Record the actual SQLite provider/version, journal mode, transaction boundaries and filesystem assumptions. Identify which connection owns each reader, writer and checkpoint attempt.
2. Reproduce contention with controlled connections and bounded synchronization. Observe long-lived read snapshots, write duration and checkpoint progress; a busy result alone does not identify which transaction or filesystem behavior caused it.
3. Shorten or reorganize the owning transaction where justified, and choose a bounded busy/retry policy that preserves operation identity. Never interpret a lost acknowledgement as proof that a write did not commit.
4. Verify the repair with overlapping readers and writes plus a clean shutdown/reopen. Report unsupported network filesystems, untested VFS behavior and durability limits. Do not disable required safety settings or force a checkpoint merely to make a benchmark green.

## Acceptance
- The controlled contention case identifies its blocking transaction or checkpoint condition.
- The repaired workload preserves data integrity and bounded retry behavior under overlapping access.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
