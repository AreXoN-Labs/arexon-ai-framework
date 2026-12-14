---
name: specialist-kubernetes-health-probes
description: "Design startup, readiness and liveness probes that reflect distinct workload states."
license: MIT
---

# Kubernetes Health Probes

## Activation
- Use when a Kubernetes service needs meaningful probe behavior.
- Do not use for using restarts to conceal an unresolved dependency or data failure.

## Procedure
1. Define what each probe is intended to establish: initialization progress, ability to accept new work or a condition recoverable through restart. Avoid assigning the same deep dependency check to every probe without considering failure propagation.
2. Choose a lightweight observable for each state and identify its resource and timing cost. A dependency outage should not automatically cause a restart storm when restarting the application cannot repair it.
3. Test cold start, slow initialization, saturated service and a downstream outage in an approved fixture. Observe traffic eligibility and restart behavior separately; a healthy endpoint response must correspond to the actual user-serving state.
4. Tune thresholds from measured behavior and the availability requirement, not simply until a deployment turns green. Record unsupported states and retained operational risk. Do not let a permissive probe certify a process that cannot perform its protected work.

## Acceptance
- Distinct fixtures demonstrate startup, readiness and restart-worthy failure semantics.
- A dependency outage does not create an unexplained restart cascade or falsely ready serving state.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
