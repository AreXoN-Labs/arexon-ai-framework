---
name: workflow-upgrade-compatibility-rehearsal
description: "Rehearse a candidate upgrade against preserved state and rollback limits."
license: MIT
---

# Rehearse a candidate upgrade against preserved state and rollback limits.

## Activation

Use when an approved product update needs local compatibility evidence. Exclude replacing the reference runtime or treating a package swap as full recovery. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Pin current and candidate artifacts, supported runtime and owned state format. Preserve the working reference and identify which user data or configuration the candidate is allowed to read or change.

2. Prepare a separate owned installation through the existing supported lifecycle. Exercise representative old-state reads and new-state writes only where the actual approved adapter supports that transition.

3. Test failure and reversal under the declared compatibility model. If new writes cannot be consumed by the earlier version, retain that irreversible limit rather than calling removal of candidate files a complete rollback.

4. Obtain independent review of exact artifacts and observations, then return an upgrade recommendation with remaining platform or distribution gaps. Actual activation, publication and data replacement remain separate authorized actions.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- Candidate compatibility is demonstrated against the declared preserved state.
- Rollback claims match actual data and artifact reversibility limits.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
