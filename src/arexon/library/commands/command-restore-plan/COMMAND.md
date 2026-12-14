---
name: command-restore-plan
description: "Prepare a non-destructive metadata restore plan. PLAN_ONLY_NO_DEDICATED_CLI."
license: MIT
---

# Prepare a non-destructive metadata restore plan

## Activation

Use when a verified snapshot may need restoration into a fresh owned state destination. Do not perform an in-place restore or replay external operations while preparing this plan.

## Interface status

PLAN_ONLY_NO_DEDICATED_CLI. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Identify the exact snapshot, verified manifest and intended project identity. Inspect whether current state or user files changed after the snapshot so the recovery objective is explicit.

2. Choose a new absent destination and document the existing adapter actual restore shape: state restore with explicit --state-dir, --snapshot and --destination. Do not execute it as part of this planning template.

3. Explain that restored metadata remains unregistered, grants are not restored and external effects are not reconciled. Define the post-restore inspection needed before any separate authorized activation or effect.

No dedicated Framework CLI command implements this whole action. Perform only the currently authorized steps with existing project tools; retain the result as a plan or review artifact.

## Acceptance

- The plan names a verified source and a fresh destination without changing live state.
- Metadata restoration, authority, activation and external replay are separate explicit decisions.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
