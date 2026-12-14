---
name: workflow-configuration-precedence-repair
description: "Repair an evidenced application precedence mismatch without altering platform controls."
license: MIT
---

# Repair an evidenced application precedence mismatch without altering platform controls.

## Activation

Use when supported configuration layers produce an unexpected effective value. Exclude editing system permissions or guessing absent session overrides. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Identify the expected application behavior, supported layers and actual invocation. Separate configuration-file contents from native evidence of the session's effective settings before selecting a cause.

2. Reproduce one conflict with owned data or existing inspection output, varying a single permitted layer at a time. Include omitted, empty and explicitly false values that a generic truthiness check could collapse.

3. Repair only the assigned parser, merge logic or documentation boundary when the observation supports it. Preserve working defaults and managed platform behavior rather than adding an undocumented override to force success.

4. Review the changed precedence and focused regression against the exact artifact. Report unobserved managed or invocation-level parameters honestly; one file scan cannot certify discovery completeness or absence of runtime overrides.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- The changed application boundary follows an evidenced supported precedence rule.
- Platform controls and unresolved effective-setting gaps remain intact.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
