---
name: specialist-data-partition-strategy
description: "Choose dataset partitions that balance pruning, skew, late writes and lifecycle operations."
license: MIT
---

# Data Partition Strategy

## Activation
- Use when dataset partitioning is a concrete read or ingestion bottleneck.
- Do not use for index selection inside a transactional database.

## Procedure
1. Describe common predicates, ingestion rates, skew and retention boundaries. Count the resulting partitions and files under realistic cardinality; a high-selectivity key can still create an impractical number of tiny partitions.
2. Compare time, bounded categorical and bucketed alternatives using the actual table format. Identify how late data, key changes and corrected records reach the intended partition, and avoid embedding sensitive identifiers into object paths.
3. Test representative scans plus the busiest and sparsest partitions. Include discovery/listing overhead, writer concurrency and backfill behavior rather than measuring one ideal filtered query.
4. Document how new values and repartitioning are handled without losing source lineage. Choose a migration path that preserves readable old generations or explicitly qualifies mixed layouts. Stop if the proposed layout makes ordinary ingestion or deletion unbounded.

## Acceptance
- Typical and skewed workloads have measured partition counts, pruning and write costs.
- Late corrections and lifecycle deletion resolve to the intended owned partitions without omission.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
