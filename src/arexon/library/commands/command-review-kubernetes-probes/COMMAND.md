---
name: command-review-kubernetes-probes
description: "Review whether Kubernetes probes express the right workload states."
license: MIT
---

# Review whether Kubernetes probes express the right workload states.

## Activation

Use when startup, readiness and liveness checks cause incorrect traffic or restarts. Exclude applying cluster changes from a review template.

## Preparation

Prepare the task context with `./arexon command command-review-kubernetes-probes "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify actual initialization, serving and stuck-process states for the workload. Separate slow startup from inability to serve and from a condition that a restart could repair.

2. Map each existing probe to observable behavior and bounded timing. Avoid external shared-dependency outages triggering restart loops across otherwise healthy replicas.

3. Exercise representative states in an approved test environment or source-reason the unavailable cases explicitly. Produce a concrete probe change and verification plan without claiming live rollout.

## Acceptance

- Probe semantics distinguish startup, traffic readiness and restart-worthy failure.
- Missing cluster execution remains unqualified rather than inferred from YAML.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
