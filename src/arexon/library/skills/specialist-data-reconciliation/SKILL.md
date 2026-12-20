---
name: specialist-data-reconciliation
description: "Compare datasets using stable keys, scoped cuts and discrepancy explanations."
license: MIT
---

# Data Reconciliation

## Activation
- Use when two datasets should represent the same declared population or transformation.
- Do not use for comparing unrelated totals without matching scope or units.

## Procedure
1. Define the reconciliation contract: population, cutoff, stable key, units and tolerated transformations. Establish whether the two sources can be observed at a compatible point or whether known lag must be represented explicitly.
2. Compare row membership before comparing aggregate values. Separate missing keys, duplicates, changed values and valid exclusions, and inspect join cardinality so many-to-many expansion does not fabricate a discrepancy.
3. Use independent totals or checksums where useful, but retain enough keyed evidence to explain a mismatch. A matching grand total can hide offsetting errors and must not replace required field-level checks.
4. Classify discrepancies with source versions and bounded examples. Re-run the same scope after a repair and preserve unresolved categories. If timestamps, currencies or retention differ, narrow the conclusion instead of declaring either source universally wrong.

## Acceptance
- Injected missing, duplicate and changed records are identified in separate discrepancy categories.
- A repaired fixture reconciles against the same population/cut without hiding excluded or unresolved records.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
