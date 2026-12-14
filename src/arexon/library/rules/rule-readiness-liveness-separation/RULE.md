---
name: rule-readiness-liveness-separation
description: "Keep traffic readiness distinct from restart-worthy liveness."
license: MIT
---

# Keep traffic readiness distinct from restart-worthy liveness.

## Activation

Apply when Kubernetes probes are added or changed. Exclude using one dependency outage as a reason to restart every replica.

## Execution

Model startup, inability to serve and a stuck process separately. A failed shared downstream dependency may make traffic inappropriate without making a restart useful. Use the actual workload failure modes and preserve recovery observations rather than copying one endpoint into every probe.

## Verification

Exercise representative states in an approved fixture or report source-only analysis; configuration presence does not qualify live cluster behavior.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
