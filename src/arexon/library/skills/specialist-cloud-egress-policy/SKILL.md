---
name: specialist-cloud-egress-policy
description: "Evaluate cloud workload egress against named destinations and data-flow requirements."
license: MIT
---

# Cloud Egress Policy

## Activation
- Use when a cloud workload needs bounded external connectivity.
- Do not use for declaring egress safe from source code or a firewall rule alone.

## Procedure
1. Map the workload identity, outbound destinations, protocols and data categories needed for the task. Include DNS, proxies, service discovery and redirects that can change the eventual destination.
2. Identify the controls that actually enforce the path in the target environment. Distinguish application validation, proxy rules and network-layer enforcement, and preserve the standard platform controls rather than treating one layer as universal.
3. Test allowed and denied synthetic destinations in an approved environment, including resolution or redirect changes where relevant. Keep test payloads inert and do not send real private data merely to demonstrate a block.
4. Document failure behavior when a required destination is unavailable or cannot be verified. No hidden alternate endpoint or broader network fallback should be introduced. Report untested address families, runtime paths or provider-specific limits as gaps rather than certifying all egress from a single successful probe.

## Acceptance
- Approved synthetic destinations remain reachable while declared forbidden paths are observably denied.
- Redirect/resolution changes and missing dependencies cannot trigger an unapproved broader fallback.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
