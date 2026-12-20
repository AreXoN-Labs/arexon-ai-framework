---
name: command-specify-rest-resource-transition
description: "Specify REST transitions that clients can observe and repeat safely."
license: MIT
---

# Specify REST transitions that clients can observe and repeat safely.

## Activation

Use when resource creation, replacement or deletion semantics are ambiguous. Exclude cosmetic path renaming without behavior change.

## Preparation

Prepare the task context with `./arexon command command-specify-rest-resource-transition "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify resource identity, supported states and actual client operations. Define inputs and the state change each method may produce before choosing response status.

2. Describe missing-resource, stale-version and conflict behavior alongside success. Separate idempotent effects from identical response bytes and state any conditional-update requirement.

3. Create HTTP acceptance examples that verify headers, body and resulting state. Include a repeated request and concurrent change under the actual promised consistency model.

## Acceptance

- Each method has a testable resource transition and failure contract.
- Repeated and stale requests cannot imply unsupported effects or concurrency guarantees.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
