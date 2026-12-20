---
name: workflow-infrastructure-drift-resolution
description: "Reconcile observed infrastructure drift into a reviewed configuration or restoration decision."
license: MIT
---

# Infrastructure Drift Resolution

## Activation

Use when actual infrastructure diverges from an approved configuration. Exclude applying plans or deleting resources to make a diff disappear.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Identify exact configuration, state, provider versions, and authorized observations. Separate expected computed changes, manual drift, stale state, and unknown values.

2. Trace why each consequential difference exists and who owns it. Decide whether to adopt the observed state, restore the baseline, or investigate further using the existing authority.

3. Prepare the assigned configuration or reconciliation proposal with dependency, data, access, and replacement impacts. Preserve persistent resources and do not simulate safety by hiding changes.

4. Request independent plan review against the actual candidate and current observations. If drift changed during review, invalidate affected conclusions rather than reusing stale approval.

5. Return the decision packet and evidence of any specifically authorized execution. Configuration convergence, live health, and recovery remain unqualified where they were not observed.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- Each consequential drift item has an evidenced disposition and accountable owner.

- Plan review preserves data, access, dependency, and execution boundaries.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
