---
name: specialist-columnar-layout
description: "Choose columnar ordering, encoding and row-group layout from an observed scan workload."
license: MIT
---

# Columnar Layout

## Activation
- Use when a columnar dataset has measured scan or pruning inefficiency.
- Do not use for changing formats without a representative workload.

## Procedure
1. Capture the query predicates, projected columns and data distribution that dominate reads. Inspect existing row groups, statistics, compression and sorting rather than treating total file size as the only cost.
2. Compare a small number of layouts on the same input snapshot. Separate column projection savings, predicate pruning, decompression cost and serialization overhead; warm object caches or different partitions can invalidate a timing comparison.
3. Check semantic edge cases during rewrite, including nulls, timestamps, decimal precision and dictionary overflow behavior. Preserve schema metadata and stable record identity so a smaller file is not accepted after silently changing values.
4. Measure end-to-end query behavior and peak rewrite memory. Recommend the simplest layout supported by the observed workload, with a reproducible example of both improvement and tradeoff. Unsupported readers or missing statistics remain explicit limitations.

## Acceptance
- Rewritten data preserves values and schema across supported readers.
- Comparable queries show measured scan/pruning behavior with cache and resource boundaries stated.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
