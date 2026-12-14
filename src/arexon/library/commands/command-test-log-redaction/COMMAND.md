---
name: command-test-log-redaction
description: "Test diagnostic redaction across success and failure paths."
license: MIT
---

# Test diagnostic redaction across success and failure paths.

## Activation

Use when logs or exported errors may disclose sensitive input values. Exclude collecting real secrets merely to test redaction.

## Preparation

Prepare the task context with `./arexon command command-test-log-redaction "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Create clearly synthetic sensitive markers and identify permitted log sinks. Define which identifiers must remain for diagnosis and which payload must never appear.

2. Exercise structured events, nested exceptions and export paths through the existing redactor. Include malformed values and callback failures that could bypass the normal formatting path.

3. Scan observed outputs for the exact markers and check diagnostic usefulness. Keep unknown sinks outside the acceptance scope rather than asserting process-wide secrecy.

## Acceptance

- Synthetic sensitive markers do not escape through tested diagnostic paths.
- Necessary correlation survives without exposing raw payload or claiming untested coverage.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
