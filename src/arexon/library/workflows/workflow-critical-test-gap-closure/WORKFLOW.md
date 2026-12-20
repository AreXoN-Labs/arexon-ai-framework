---
name: workflow-critical-test-gap-closure
description: "Close a required behavioral test gap without mistaking coverage for a fixed defect."
license: MIT
---

# Close a required behavioral test gap without mistaking coverage for a fixed defect.

## Activation

Use when a concrete acceptance requirement lacks a discriminating regression. Exclude adding redundant assertion counts or weakening required cases for green results. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Map the missing requirement to a public seam and plausible incorrect behavior. Inspect existing cases first so the new test fills an actual observable gap instead of duplicating a convenient implementation assertion.

2. Define a minimal fixture and independent expected observation. Include the relevant edge or failure case and state preservation where a returned status alone cannot establish correctness.

3. Run the case and distinguish preexisting success from a reproduced defect. Repair implementation only when necessary and authorized; an already passing new case is coverage evidence rather than proof of a fixed bug.

4. Execute affected regression and obtain review appropriate to the change. Update the exact acceptance evidence while preserving required skipped or unavailable checks; neither test count nor line percentage closes a feature by itself.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- The case detects a meaningful violation of the named requirement.
- Implementation repair and newly added coverage are reported separately.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
