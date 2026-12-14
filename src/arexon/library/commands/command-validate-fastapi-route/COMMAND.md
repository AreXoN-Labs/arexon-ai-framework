---
name: command-validate-fastapi-route
description: "Validate a FastAPI route through its real application boundary."
license: MIT
---

# Validate a FastAPI route through its real application boundary.

## Activation

Use when route inputs, dependencies or response serialization changed. Exclude testing only a directly called endpoint function.

## Preparation

Prepare the task context with `./arexon command command-validate-fastapi-route "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify path, query and body schemas plus actual dependency and exception-handler configuration. Preserve the project installed validation-library conventions.

2. Exercise malformed and omitted values before domain effects. Include yielded dependency cleanup and response-model rejection where the route owns those behaviors.

3. Run the focused application test seam with dependency failure and invalid handler output. Treat streaming completion and background work separately from constructing a response object.

## Acceptance

- Runtime input and output contracts match the declared route behavior.
- Dependency cleanup and failure mapping are observed through the adapter.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
