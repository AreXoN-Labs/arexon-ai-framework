---
name: command-write-testable-prd
description: "Write requirements with observable acceptance and open decisions."
license: MIT
---

# Write requirements with observable acceptance and open decisions.

## Activation

Use when an approved problem must become a concrete product requirements document. Exclude silently selecting architecture or treating unresolved choices as settled.

## Preparation

Prepare the task context with `./arexon command command-write-testable-prd "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Reconcile accepted decisions, users and exclusions before drafting. Name the outcome and distinguish mandatory behavior from proposed interface or implementation preferences.

2. Describe states, inputs, outputs and exceptional paths with observable examples. Include partial completion and permission-limited behavior where they change the user result.

3. Trace every requirement to the objective and list unresolved owners and dependencies. Keep unsupported performance adjectives out of acceptance unless a meaningful measurement is defined.

## Acceptance

- Required behavior has testable success and failure boundaries.
- Open decisions and excluded scope remain visible.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
