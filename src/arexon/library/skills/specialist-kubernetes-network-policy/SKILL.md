---
name: specialist-kubernetes-network-policy
description: "Review Kubernetes network paths with an explicit allow/deny connectivity matrix."
license: MIT
---

# Kubernetes Network Policy

## Activation
- Use when a Kubernetes workload has a concrete ingress or egress restriction requirement.
- Do not use for treating an unverified policy object as proof of network enforcement.

## Procedure
1. Map workload identities, namespaces, required destinations and relevant DNS/control paths. Separate ingress from egress and identify which network-policy implementation actually enforces the cluster's objects.
2. Write the expected allowed and denied connections before changing configuration. Include cross-namespace traffic and application dependencies; a label selector that matches no pod may produce a misleadingly quiet test.
3. Use an approved synthetic connectivity fixture to test both permitted service paths and blocked destinations. Observe the actual path and protocol instead of inferring enforcement from object presence or a successful apply command.
4. Check rollout and failure behavior, including newly labeled pods and unavailable DNS. Preserve existing controls while diagnosing a mismatch; do not broaden all traffic merely to restore a green health indicator. Report unsupported protocol, runtime or network-plugin scope explicitly.

## Acceptance
- The observed connectivity matrix matches required positive and negative paths for the tested implementation.
- Selector changes and new pods do not silently widen access or break mandatory dependencies.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
