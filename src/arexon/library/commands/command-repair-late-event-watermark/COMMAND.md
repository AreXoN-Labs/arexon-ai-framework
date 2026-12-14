---
name: command-repair-late-event-watermark
description: "Repair incremental ingestion that loses late or corrected records."
license: MIT
---

# Repair incremental ingestion that loses late or corrected records.

## Activation

Use when a high-water mark ignores valid late arrivals or source corrections. Exclude blindly restarting the whole historical dataset.

## Preparation

Prepare the task context with `./arexon command command-repair-late-event-watermark "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin source ordering, availability time and current watermark semantics. Construct a late record and a correction older than the largest observed event time.

2. Choose the existing overlap, version or reconciliation mechanism that covers those cases. Keep checkpoint advancement after successful covered writes, not after reading a prefix.

3. Test failure before checkpoint commit and replay the covered interval. Compare destination identities and corrections without claiming exactly-once external effects from a watermark alone.

## Acceptance

- Late and corrected records survive the declared ingestion window.
- Failed partial work cannot advance a falsely complete checkpoint.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
