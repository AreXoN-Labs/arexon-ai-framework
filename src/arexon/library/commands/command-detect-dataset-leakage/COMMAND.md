---
name: command-detect-dataset-leakage
description: "Find information leakage in an ML evaluation dataset."
license: MIT
---

# Find information leakage in an ML evaluation dataset.

## Activation

Use when evaluation scores may use shared entities or future target information. Exclude claiming a model quality improvement before repairing split integrity.

## Preparation

Prepare the task context with `./arexon command command-detect-dataset-leakage "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin training, validation and evaluation identities plus preprocessing fit boundaries. Identify entity, time and target-derived fields that could connect the splits.

2. Construct checks for overlapping entities and information unavailable at prediction time. Inspect fitted transformations rather than assuming a row-level split isolates all information.

3. Rebuild only the permitted evaluation fixture under a clean boundary and compare outcomes. Keep the contaminated historical score labeled and avoid tuning on the held-out repair set.

## Acceptance

- Split and preprocessing checks expose the suspected leakage mechanism.
- A clean evaluation is not mixed with the contaminated headline result.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
