---
name: command-localize-interface-state
description: "Localize interface states without corrupting canonical values."
license: MIT
---

# Localize interface states without corrupting canonical values.

## Activation

Use when locale changes affect plural messages, editable values or layout. Exclude translating user data or altering product terminology without scope.

## Preparation

Prepare the task context with `./arexon command command-localize-interface-state "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Inventory complete messages and canonical numeric/date values for the target flow. Identify locale ownership and distinguish displayed formatting from serialized API data.

2. Use the existing plural and interpolation mechanisms with complete messages. Preserve field values across locale changes instead of reparsing formatted strings under a different convention.

3. Exercise zero, one, several, missing translations and long labels. Check rendered error/loading states and direction-sensitive layout through available interface tools.

## Acceptance

- Messages follow locale rules without fragment-order assumptions.
- Locale changes preserve canonical data, fallback meaning and usable layout.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
