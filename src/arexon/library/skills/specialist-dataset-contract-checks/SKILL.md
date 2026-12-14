---
name: specialist-dataset-contract-checks
description: "Validate a dataset consumer contract before incompatible records reach downstream analysis."
license: MIT
---

# Dataset Contract Checks

## Activation
- Use when a dataset has named consumers with required types, keys and freshness.
- Do not use for general exploratory analysis without a consumer contract.

## Procedure
1. Describe the consumer-facing columns, units, null rules, uniqueness and allowed values. Separate requirements enforced per record from partition-level constraints such as row counts or freshness; samples alone cannot prove either class universally.
2. Build a small valid partition and representative violations, including a missing column, an unexpected category, a duplicated key and a value expressed in the wrong unit. Decide whether each failure rejects a record, quarantines a partition or alerts an owner.
3. Place checks at the handoff boundary before downstream publication. Preserve failed input identity and bounded diagnostics without copying sensitive values into error logs; a parsing default must not turn a rejected value into a valid zero.
4. Report checked coverage and the unexamined remainder. If a necessary source field or reference table is unavailable, mark the contract incomplete rather than publishing a synthetic pass.

## Acceptance
- A violating fixture is rejected or quarantined according to the declared contract.
- Valid input preserves expected row counts, units and keys through publication.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
