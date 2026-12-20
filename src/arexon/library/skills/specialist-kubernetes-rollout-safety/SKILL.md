---
name: specialist-kubernetes-rollout-safety
description: "Plan a Kubernetes rollout with explicit readiness, capacity and rollback observations."
license: MIT
---

# Kubernetes Rollout Safety

## Activation
- Use when a Kubernetes workload revision will change serving pods.
- Do not use for installing Kubernetes or inferring support from an unexecuted manifest.

## Procedure
1. Identify the controller, desired revision, traffic path and availability requirement. Compare requested replica transitions with actual capacity and dependencies; a syntactically valid manifest may still require unavailable scheduling resources.
2. Inspect the interaction of readiness, termination and disruption settings. Determine when a new pod may receive traffic and how an old pod drains work, including long requests or workers with external effects.
3. Rehearse a failing revision and a partially available dependency in an approved fixture. Observe rollout progress and client outcomes rather than accepting a successful submission response as proof that the service was updated.
4. Define rollback to an exact compatible revision and verify configuration/data compatibility before relying on it. Do not undo database changes or repeat external work by assumption. Missing cluster observations or unavailable capacity must remain explicit rollout blockers, not reasons to weaken probes blindly.

## Acceptance
- Controlled good and bad revisions exercise readiness, traffic draining and bounded availability behavior.
- Rollback uses an identified compatible revision and reports unresolved data or external-effect consequences.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
