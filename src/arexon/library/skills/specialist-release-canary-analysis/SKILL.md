---
name: specialist-release-canary-analysis
description: "Evaluate a canary release using comparable traffic, guardrails and explicit rollback criteria."
license: MIT
---

# Release Canary Analysis

## Activation
- Use when a deployment exposes a bounded population to a candidate revision.
- Do not use for claiming a safe rollout from health checks without representative user outcomes.

## Procedure
1. Define candidate/control versions, exposure unit, traffic allocation and the outcomes that gate expansion. Include error, latency and correctness signals appropriate to the release rather than relying on one aggregate success metric.
2. Check comparability and instrumentation before interpreting differences. Traffic mix, warm caches, missing telemetry or dependency incidents can make a small canary look misleadingly good or bad.
3. Inspect time-aligned outcomes with denominators and uncertainty, preserving failed and incomplete requests. Use predefined stop/escalation rules and avoid extending or slicing the window until the desired result appears.
4. Confirm that rollback returns traffic to an identified compatible revision and does not assume reversal of prior data changes. Record the observed scope and remaining population risk. If required telemetry is absent, mark the rollout decision unresolved instead of interpreting missing errors as zero errors.

## Acceptance
- Canary/control results have comparable exposure, versions and complete visible denominators.
- Expansion or rollback follows declared criteria, with unavailable telemetry and irreversible effects explicit.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
