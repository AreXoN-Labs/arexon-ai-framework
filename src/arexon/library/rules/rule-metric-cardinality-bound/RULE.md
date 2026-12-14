---
name: rule-metric-cardinality-bound
description: "Bound diagnostic metric labels by the actual aggregation need."
license: MIT
---

# Bound diagnostic metric labels by the actual aggregation need.

## Activation

Apply when metrics use task IDs, user IDs or arbitrary strings as labels. Exclude dropping necessary trace correlation information.

## Execution

Use bounded categories for aggregate metrics and retain per-operation identity in the appropriate bounded trace channel. Unbounded label combinations can dominate memory and storage even when each event is small. Preserve missing-data interpretation when changing aggregation.

## Verification

Exercise several distinct synthetic IDs and verify aggregate label growth follows the declared bounded set rather than input cardinality.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
