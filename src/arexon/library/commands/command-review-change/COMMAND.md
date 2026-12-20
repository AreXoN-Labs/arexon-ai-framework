---
name: command-review-change
description: "Request a bounded independent change review. PLAN_ONLY_NO_DEDICATED_CLI."
license: MIT
---

# Request a bounded independent change review

## Activation

Use when a substantive change needs review against its actual requirement. Do not have the author independently approve their own artifact.

## Interface status

PLAN_ONLY_NO_DEDICATED_CLI. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Identify the exact changed files and artifact digest, acceptance requirement and relevant execution evidence. Avoid sending the full repository history when a small concrete diff and caller example suffice.

2. Choose an independent reviewer only when the host supports delegation under current authority. Ask for reproducible correctness, regression or security findings scoped to the changed behavior.

3. Resolve substantiated findings and retain their disposition. If code changes after review, bind any renewed approval to the new digest and rerun only checks affected by the correction.

No dedicated Framework CLI command implements this whole action. Perform only the currently authorized steps with existing project tools; retain the result as a plan or review artifact.

## Acceptance

- Review records identify author, reviewer, exact artifact and stated assurance scope.
- Unresolved findings or missing required checks remain visible rather than becoming an automatic PASS.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
