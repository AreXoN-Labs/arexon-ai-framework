---
name: command-diagnose-defect
description: "Prepare and execute a minimal defect diagnosis. PLAN_ONLY_NO_DEDICATED_CLI."
license: MIT
---

# Prepare and execute a minimal defect diagnosis

## Activation

Use for an observed failure with a bounded reproduction or inspectable input boundary. Do not replace a failed operation with another channel to evade a denial.

## Interface status

PLAN_ONLY_NO_DEDICATED_CLI. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Record expected behavior, observed output and the first relevant error layer. Build the smallest permitted case that can separate likely causes without changing unrelated configuration.

2. Form a falsifiable explanation and choose a new observation that could reject it. Preserve failure diagnostics and avoid repeated attempts whose inputs and conditions have not changed.

3. When a cause is established and a fix is in scope, add a discriminating regression and repair the owning boundary. Report tests actually executed and keep unavailable integration checks separate.

No dedicated Framework CLI command implements this whole action. Perform only the currently authorized steps with existing project tools; retain the result as a plan or review artifact.

## Acceptance

- The diagnosis explains the observed failure through a distinguishing piece of evidence.
- A fix, if made, preserves the counterexample and does not manufacture success by weakening required checks.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
