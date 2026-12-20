---
name: template-deployment-canary-record
description: "Record a bounded canary observation and decision threshold."
license: MIT
---

# Record a bounded canary observation and decision threshold.

## Activation

Use when an explicitly authorized limited rollout needs a comparison record. Exclude starting deployments or calling a small sample universally representative. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- exposure: {candidate_digest, baseline, audience_or_fraction, duration, existing_authority}.
- signals: [{metric, denominator, baseline_window, threshold, observation_source}].
- decisions: {stop_conditions, confounders, rollback_owner, unknown_effects, actual_outcome}.

1. Choose signals that could detect the intended failure before exposure, including correctness and error rate rather than only latency. Keep workload and population differences visible when interpreting an apparent change.

2. Record observations and the permitted next decision without performing rollout or rollback merely because a threshold field is filled. A canary that never ran remains a plan, and a quiet interval does not establish absence of rare failures. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The decision refers to the exact exposure and observed signals.
- Execution authority, sample limits and rollback readiness remain explicit.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
