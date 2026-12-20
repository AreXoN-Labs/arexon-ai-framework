---
name: workflow-test-flakiness-investigation
description: "Resolve a flaky test through a bounded causal experiment."
license: MIT
---

# Resolve a flaky test through a bounded causal experiment.

## Activation

Use when repeated identical-looking checks alternate between pass and failure. Exclude rerunning until green or skipping a required case to stabilize the suite. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Retain a failing observation with order, seed, input and environment evidence. Verify the intended behavior independently before deciding whether the product or test harness owns the defect.

2. Choose a discriminating experiment on state isolation, ordering or synchronization. Bound repetitions and preserve every observed result rather than hiding earlier failures behind the final successful run.

3. Implement a supported correction after the mechanism is established. Replace uncontrolled timing assumptions with explicit coordination where appropriate, keeping the assertion and meaningful resource bounds intact.

4. Run the original and distinguishing conditions again, then request review appropriate to the change. If the cause remains unknown, return evidence and the next observation rather than claiming permanent stability from a short quiet interval.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- The correction addresses an evidenced source of outcome variation.
- Repetition counts, failures and remaining nondeterminism remain visible.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
