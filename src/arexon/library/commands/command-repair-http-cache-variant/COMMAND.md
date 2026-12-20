---
name: command-repair-http-cache-variant
description: "Repair a cache that mixes negotiated HTTP variants."
license: MIT
---

# Repair a cache that mixes negotiated HTTP variants.

## Activation

Use when the same URL returns stale or wrong-language cached content. Exclude generic in-process memoization without an HTTP cache contract.

## Preparation

Prepare the task context with `./arexon command command-repair-http-cache-variant "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify selecting headers, stored validators and freshness metadata. Reproduce two requests that share a URL but require different representations.

2. Include declared variation dimensions in cache lookup and preserve no-store behavior. Treat not-modified responses as metadata updates to the correct stored representation, not empty bodies.

3. Test stale revalidation, changed validators and conflicting variants. Keep weak-validator semantics separate from byte-exact integrity and conditional mutation guarantees.

## Acceptance

- Distinct negotiated variants cannot reuse the wrong stored body.
- Revalidation and non-storage directives retain their declared behavior.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
