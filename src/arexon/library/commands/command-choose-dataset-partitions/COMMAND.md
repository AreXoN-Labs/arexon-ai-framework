---
name: command-choose-dataset-partitions
description: "Choose dataset partitions from a real access and write pattern."
license: MIT
---

# Choose dataset partitions from a real access and write pattern.

## Activation

Use when partition pruning, skew or late writes create a measured dataset issue. Exclude partitioning by every convenient column.

## Preparation

Prepare the task context with `./arexon command command-choose-dataset-partitions "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin representative filters, write frequency, data volume and retention needs. Identify high-cardinality dimensions and skew before choosing a partition key.

2. Compare a small set of layouts using expected pruning and write amplification. Include late-arrival handling and operations that touch many tiny partitions.

3. Validate the proposed layout on a bounded representative slice where available. Report measured scans separately from estimates and retain migration and maintenance implications.

## Acceptance

- The proposal addresses observed access and write constraints.
- Skew, small partitions and late-data costs remain visible.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
