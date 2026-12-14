---
name: workflow-authorization-policy-change
description: "Change an authorization rule through explicit policy decisions and positive and negative boundary checks."
license: MIT
---

# Authorization Policy Change

## Activation

Use when an approved role or ownership rule changes who can perform an action. Exclude granting live access or treating hidden UI controls as enforcement.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Freeze the policy baseline, principal types, resource relationships, and decision authority. Enumerate existing allowed and denied combinations before changing enforcement code.

2. Resolve ambiguous cases with the owner, including indirect identifiers, ownership transfer, and inactive principals. Keep confidentiality-driven error behavior separate from ordinary missing-resource semantics.

3. Implement assigned enforcement seams and test allowed, denied, forged, and cross-resource requests with synthetic identities. Check background and alternate entry points relevant to scope.

4. Obtain independent security review of the matrix and actual enforcement paths. Preserve unexecuted services and infrastructure permissions instead of claiming universal policy coverage.

5. Return the policy version, boundary evidence, and migration prerequisites for existing roles. Live grants, account changes, and deployment remain separately authorized actions.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- The changed policy has explicit allowed and denied behavior at actual enforcement seams.

- Synthetic negative cases and independent review support the bounded claim.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
