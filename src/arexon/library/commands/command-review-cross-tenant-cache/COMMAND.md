---
name: command-review-cross-tenant-cache
description: "Review a cache for cross-tenant identity contamination."
license: MIT
---

# Review a cache for cross-tenant identity contamination.

## Activation

Use when shared caches or joins could mix tenant-scoped data. Exclude probing real customer records without authorized scope.

## Preparation

Prepare the task context with `./arexon command command-review-cross-tenant-cache "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify tenant identity propagation through the request, storage key and cache lookup. Use synthetic tenants with deliberately overlapping local object IDs.

2. Test warm-cache reuse, exports and joined records under the actual tenant boundary. Inspect whether a global object identifier bypasses the intended scope.

3. Propose the smallest key or admission correction and test invalidation after context changes. Keep source review separate from any unexecuted production isolation claim.

## Acceptance

- Overlapping local IDs cannot retrieve another synthetic tenant data.
- Context drift and exports preserve the declared tenant boundary.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
