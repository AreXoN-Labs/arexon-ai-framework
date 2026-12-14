---
name: workflow-cache-policy-revalidation
description: "Revalidate a cache policy after semantic input or algorithm changes."
license: MIT
---

# Revalidate a cache policy after semantic input or algorithm changes.

## Activation

Use when a cache update may reuse stale decisions or derived context. Exclude persisting live grants or prioritizing hit rate over required information. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Freeze the current cache purpose, key dimensions and retained data. Identify source, project, scope and algorithm changes that could alter the meaning of an otherwise identical request.

2. Build a true-repeat case and one discriminating drift case per relevant dimension. Include source withdrawal and an unaffected entry so targeted invalidation can be checked without indiscriminately erasing valid state.

3. Implement the assigned key or invalidation change with existing mechanisms. Verify detached exports, bounded retention and any required fresh-byte checks before accepting a warm decoded result.

4. Review correctness and actual preparation cost together. Preserve mandatory instructions and dependencies on cache misses, and keep unavailable native token counters unknown rather than converting smaller bytes into claimed token savings.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- Valid repeats reuse current results without crossing semantic or permission scope.
- Drift and withdrawal invalidate affected lineage while preserving unaffected valid entries.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
