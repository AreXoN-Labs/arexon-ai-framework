---
name: specialist-infrastructure-drift-review
description: "Classify infrastructure drift and prepare an ownership-aware reconciliation decision."
license: MIT
---

# Infrastructure Drift Review

## Activation
- Use when declared infrastructure and observed resources disagree.
- Do not use for automatically deleting every resource absent from a configuration file.

## Procedure
1. Pin the declared configuration, state backend and resource inventory scope. Distinguish tool-managed resources from user-owned or externally managed objects before proposing any reconciliation action.
2. Compare observed attributes with the desired specification and identify defaults, generated values or provider normalization that explain harmless differences. Treat missing observation as unknown rather than verified absence.
3. Classify each material difference as an intentional external change, stale declaration, unexpected mutation or unresolved ownership. Trace dependencies so reverting one attribute does not break another approved system.
4. Prepare a scoped plan that preserves unowned resources and explains replacement, downtime and state consequences. Validate it through read-only planning or an approved fixture. Do not apply a broad refresh/recreate operation merely to make the drift report empty, and retain exact evidence for unresolved differences.

## Acceptance
- The report distinguishes managed/unmanaged resources and explains material attribute differences.
- Any proposed reconciliation has a bounded impact and preserves unrelated owned infrastructure.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
