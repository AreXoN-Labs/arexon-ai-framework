---
name: command-triage-dependency-advisory
description: "Triage a security advisory against the exact reachable artifact."
license: MIT
---

# Triage a security advisory against the exact reachable artifact.

## Activation

Use when an advisory names a dependency present or suspected in the project. Exclude equating a product-family mention with a proven exploitable installation.

## Preparation

Prepare the task context with `./arexon command command-triage-dependency-advisory "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the installed or shipped component version, provider and provenance. Read the actual advisory scope through permitted current authoritative evidence when available.

2. Trace affected code reachability and relevant configuration. Separate confirmed applicability, explicit non-applicability and unresolved backport or vendor evidence.

3. Prepare a bounded mitigation or update recommendation with verification needs. Do not install binaries, suppress a finding or declare safety solely from a version string.

## Acceptance

- Applicability follows exact artifact and reachable-use evidence.
- Unknown patch or backport status remains explicit.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
