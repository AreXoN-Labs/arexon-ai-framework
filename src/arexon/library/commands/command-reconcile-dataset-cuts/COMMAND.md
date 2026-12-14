---
name: command-reconcile-dataset-cuts
description: "Explain dataset discrepancies using comparable keyed cuts."
license: MIT
---

# Explain dataset discrepancies using comparable keyed cuts.

## Activation

Use when two dataset totals disagree despite apparently matching schemas. Exclude comparing snapshots from incompatible time or population boundaries.

## Preparation

Prepare the task context with `./arexon command command-reconcile-dataset-cuts "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Align observation time, identity, filters and record grain before comparing totals. Keep revisions and duplicate delivery separate from distinct observations.

2. Compare missing keys and changed fields, then aggregate discrepancies by likely mechanism. Retain null, zero and absent-record differences instead of normalizing them away.

3. Independently verify discrepancy totals on a small slice and produce a bounded correction proposal. Preserve inaccessible records and non-comparable cuts as unresolved evidence.

## Acceptance

- Keyed differences reconcile to aggregate discrepancies.
- Scope mismatch cannot be mistaken for an unexplained data defect.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
