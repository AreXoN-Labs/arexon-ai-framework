---
name: command-test-authorization-matrix
description: "Test actor-action-resource authorization including denied cases."
license: MIT
---

# Test actor-action-resource authorization including denied cases.

## Activation

Use when a changed policy boundary needs explicit allowed and rejected examples. Exclude treating imported metadata as an authority grant.

## Preparation

Prepare the task context with `./arexon command command-test-authorization-matrix "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Freeze the actor, action, resource and scope matrix from the actual policy contract. Include cross-resource, missing-scope and default-deny cases before evaluating success.

2. Exercise the real authorization boundary using owned fixtures. Verify rejection occurs before the protected callback or mutation, not merely after a result is produced.

3. Inspect stale, foreign and changed-context credentials within the permitted test seam. Preserve standard host permissions and report the exact policy scope tested.

## Acceptance

- Only explicitly allowed matrix entries reach the protected operation.
- Denied cases have no hidden effect and no fabricated fallback authority.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
