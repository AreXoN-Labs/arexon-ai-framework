---
name: specialist-dataset-lineage
description: "Produce field-level dataset lineage that connects transformations to exact input versions."
license: MIT
---

# Dataset Lineage

## Activation
- Use when a derived dataset needs traceable field and transformation origins.
- Do not use for a generic dependency diagram without data provenance requirements.

## Procedure
1. Start from the output fields and their consumers. Identify source datasets, version or partition identities, join keys and transformations; distinguish directly copied values from aggregates, lookups and inferred labels.
2. Walk a representative output row back through each transformation. Record filters, joins that change cardinality, timezone conversions and defaulting rules. A table-level arrow is insufficient when different columns come from different sources or permissions.
3. Represent lineage as versioned data rather than executable instructions. Missing source identity stays unresolved; do not attach a convenient nearby document as fabricated support for a transformation you could not trace.
4. Change one input version in a fixture and identify the outputs and quality evidence affected by it. Preserve valid unrelated lineage, and provide a clear recomputation or withdrawal path for dependent outputs.

## Acceptance
- A selected output field resolves to exact input versions and named transformations.
- Changing or withdrawing one input identifies affected derived outputs without deleting unrelated lineage.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
