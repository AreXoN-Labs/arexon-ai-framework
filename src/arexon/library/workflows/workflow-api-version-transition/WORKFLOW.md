---
name: workflow-api-version-transition
description: "Move an API consumer contract through a compatible version transition with explicit retirement evidence."
license: MIT
---

# Api Version Transition

## Activation

Use when an approved API behavior must evolve while existing consumers remain active. Exclude deploying a version or removing unknown consumers automatically.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Inventory callers, current requests, response variants, and compatibility commitments. Freeze the candidate contract and identify semantic changes that schema validation alone cannot detect.

2. Choose coexistence, additive evolution, or an explicit breaking version. If caller inventory is incomplete, preserve the old path or make retirement contingent on new evidence.

3. Implement only assigned contract and consumer seams, then test old and new examples, invalid requests, and partial effects. Treat duplicate-effect behavior as a separate acceptance condition.

4. Request independent compatibility review using the exact diff and caller cases. Resolve findings before proposing rollout; stale test artifacts cannot qualify a changed contract.

5. Prepare migration, observation, and retirement gates with owners. Record actual checks and leave network deployment, consumer completion, and production retirement unqualified unless observed.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- Known consumers have explicit transition states and compatibility evidence.

- Retirement depends on observed migration and the existing owner gate.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
