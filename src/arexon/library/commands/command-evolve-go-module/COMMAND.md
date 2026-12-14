---
name: command-evolve-go-module
description: "Change a Go module without relying on local workspace replacements."
license: MIT
---

# Change a Go module without relying on local workspace replacements.

## Activation

Use when Go imports or dependency constraints change across module boundaries. Exclude an unrequested dependency-wide upgrade.

## Preparation

Prepare the task context with `./arexon command command-evolve-go-module "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify the module path, supported Go version and active workspace replacements. Locate the exact imports affected by the proposed change.

2. Update only the intended manifest and source boundary. Check semantic import versions, internal packages and checksum differences for unexplained resolver side effects.

3. Test the affected module independently of workspace-only replacements where permitted. Preserve unavailable external resolution as a limit rather than silently falling back to local sources.

## Acceptance

- Manifest and checksum changes correspond to the intended update.
- The advertised module boundary does not require undocumented local replacements.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
