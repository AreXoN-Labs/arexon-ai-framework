---
name: command-align-api-errors
description: "Align API failures with stable client recovery decisions."
license: MIT
---

# Align API failures with stable client recovery decisions.

## Activation

Use when status codes and structured error bodies give conflicting meanings. Exclude exposing internal exceptions as a public recovery contract.

## Preparation

Prepare the task context with `./arexon command command-align-api-errors "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. List the recovery decisions clients need for invalid input, conflicts and temporary failure. Separate machine-readable categories from editable human wording.

2. Trace domain exceptions through the actual transport serializer. Preserve partial-effect or resumable-operation information instead of implying every failure rolled back all work.

3. Exercise malformed input, unexpected dependency failure and an unrecognized proxy response. Verify status, category and body together through the public adapter.

## Acceptance

- Clients can choose the documented recovery path without parsing messages.
- Unknown responses and partial effects remain distinguishable from valid empty success.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
