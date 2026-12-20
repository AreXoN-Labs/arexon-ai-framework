---
name: command-preserve-invalid-form-draft
description: "Preserve a Django user draft across failed validation."
license: MIT
---

# Preserve a Django user draft across failed validation.

## Activation

Use when invalid form or formset submission loses values or related edits. Exclude changing model persistence policy outside the editing workflow.

## Preparation

Prepare the task context with `./arexon command command-preserve-invalid-form-draft "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Reproduce a bound invalid submission and identify initial values, cleaned data and model state. Include a formset with existing rows and management metadata.

2. Keep submitted data attached to redisplayed errors. Align save(commit=False), related saves and deletion handling with the actual operation commit boundary.

3. Test correction, missing management metadata and related-save failure. Verify displayed values and stored changes instead of accepting a response that only renders field errors.

## Acceptance

- Invalid input remains editable without silent draft replacement.
- Related rows and missing formset metadata cannot cause unintended empty-set deletion.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
