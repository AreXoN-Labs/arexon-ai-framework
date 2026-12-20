---
name: workflow-canary-observation-decision
description: "Turn authorized canary observations into a bounded continuation decision."
license: MIT
---

# Turn authorized canary observations into a bounded continuation decision.

## Activation

Use when a limited candidate exposure has real baseline and outcome evidence. Exclude launching a deployment or assuming silence proves all-user reliability. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Pin candidate, baseline, exposure population and observation window. Reconcile instrumentation and denominators before comparing errors, latency or business outcomes across the two populations.

2. Check the predefined stop and continuation conditions against actual observations. Preserve low support, workload changes and telemetry gaps rather than treating missing samples as zero failures.

3. Investigate a material anomaly through the existing owned process, using already authorized controls only. Record partial or unknown effects and do not trigger rollback merely because a template contains a rollback field.

4. Present continuation, hold or recovery recommendations with exact evidence and the responsible operator. Distinguish observed canary behavior from general availability, broader platform support and authority to increase exposure.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- The recommendation follows observed signals under the declared exposure conditions.
- Sample uncertainty, telemetry gaps and execution authority remain explicit.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
