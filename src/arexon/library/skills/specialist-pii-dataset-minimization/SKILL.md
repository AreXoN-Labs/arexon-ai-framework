---
name: specialist-pii-dataset-minimization
description: "Reduce sensitive fields in an analytical dataset while preserving the approved analysis purpose."
license: MIT
---

# Pii Dataset Minimization

## Activation
- Use when a dataset unnecessarily exposes direct or linkable personal fields.
- Do not use for a claim that pseudonymization alone makes data anonymous.

## Procedure
1. Define the analytical purpose, required joins and authorized recipients. Map direct identifiers, quasi-identifiers and free-text fields to that purpose instead of retaining every source column for possible future usefulness.
2. Choose removal, coarser aggregation or a scoped surrogate according to the actual need. Consider linkage across datasets and small groups; a hashed identifier may remain linkable and should not be described as anonymous by default.
3. Test the reduced schema with representative legitimate queries and synthetic sensitive canaries. Inspect exports, error samples and temporary artifacts so a clean output table does not hide a leak through diagnostics or staging.
4. Document residual linkability, access assumptions and the effect on analytical validity. Preserve lineage to the transformation without copying sensitive originals into the report. If the required purpose cannot be met under the permitted data scope, expose that conflict for a scoped decision.

## Acceptance
- Approved analysis works using the minimized fields and stated aggregation rules.
- Synthetic sensitive values are absent from outputs and diagnostic artifacts within the checked scope.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
