---
name: specialist-release-evidence-reconciliation
description: "Reconcile a proposed release evidence set with the exact artifact, revision, and remaining gates."
license: MIT
---

# Release Evidence Reconciliation

## Activation

Use when an AreXoN candidate is being prepared for a release-readiness decision. The outcome is to reconcile a proposed release evidence set with the exact artifact, revision, and remaining gates. Exclude creating a Release, tagging, merging, or treating green CI as full product qualification.

## Procedure

1. Identify the candidate revision, build inputs, artifact digests, intended platform claims, and applicable release criteria. Compare the candidate to the last reviewed baseline and list all changed evidence scopes.

2. Trace required checks, installation outcomes, compatibility, recovery, security, notices, documentation, and independent review to the actual candidate. Keep skipped platforms and unavailable native tests separate from successful jobs.

3. Reconcile public claims, changelog, known limitations, and acceptance records with observed results. Review outgoing content and newly reachable history for public suitability using existing project procedures.

4. Prepare a release decision record listing satisfied, partial, blocked, and unexecuted criteria with owners. Preserve the explicit publication and merge gates; evidence reconciliation alone cannot grant authority to ship.

## Acceptance

- The record ties all material release claims to exact candidate artifacts and scoped evidence.

- Unqualified platforms, unresolved findings, publication gates, and inherited limitations remain visible.

## Provenance

Original AreXoN Labs procedure under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Catalog inclusion does not establish effectiveness, source equivalence, or permission for external actions.
