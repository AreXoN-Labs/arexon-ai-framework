---
name: command-review-container-runtime-payload
description: "Review what a container actually ships and needs at runtime."
license: MIT
---

# Review what a container actually ships and needs at runtime.

## Activation

Use when a container candidate includes unnecessary build or sensitive payload. Exclude installing a new container engine or running untrusted images.

## Preparation

Prepare the task context with `./arexon command command-review-container-runtime-payload "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the candidate image or permitted inventory and identify the required process path. Separate build-only tools, runtime libraries and operating-system payload.

2. Inspect files, users, writable paths and embedded configuration against that need. Remove only evidenced unnecessary material through the existing build definition and preserve required notices.

3. Exercise the supported runtime behavior when authorized and inspect the resulting candidate. Report inventory-only findings separately from executed container isolation or security guarantees.

## Acceptance

- Payload reduction preserves the required process and dependency behavior.
- Secrets, rights obligations and unexecuted runtime claims remain explicit.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
