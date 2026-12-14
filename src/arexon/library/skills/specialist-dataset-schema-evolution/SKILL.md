---
name: specialist-dataset-schema-evolution
description: "Assess producer schema changes against versioned dataset consumers and stored partitions."
license: MIT
---

# Dataset Schema Evolution

## Activation
- Use when a producer changes an existing dataset schema or encoding.
- Do not use for application database migrations that do not alter exported datasets.

## Procedure
1. Inventory producer versions, consumer readers and historical partitions. Classify the proposed change by meaning as well as storage type: a renamed identifier or new timestamp interpretation can break a reader despite remaining parseable.
2. Compare representative old and new partitions using the actual reader. Exercise absent optional fields, newly required fields, changed enumeration values and precision loss; document the compatibility direction instead of calling every additive change safe.
3. Choose an explicit compatibility window. Where dual versions are needed, describe which writer emits each version, how consumers choose it and how mismatched combinations are rejected. Keep original partitions available during a reversible transition.
4. Validate migration counts and reader behavior before changing the advertised schema. Stop the rollout when mixed versions produce different business meanings or when a required consumer cannot identify its accepted version.

## Acceptance
- Old and new reader/partition combinations have explicit observed compatibility results.
- The advertised schema version matches the published partition and preserves declared meanings.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
