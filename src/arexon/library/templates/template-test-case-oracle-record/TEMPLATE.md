---
name: template-test-case-oracle-record
description: "Specify a behavioral test and its independent expected outcome."
license: MIT
---

# Specify a behavioral test and its independent expected outcome.

## Activation

Use when a regression test needs a clear defect-detection purpose. Exclude creating paperwork for assertions whose meaning is already obvious. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- requirement: {acceptance_locator, observable_invariant, public_seam}.
- fixture: {input_identity, minimal_setup, expected_output_or_effect, expected_error}.
- discrimination: {plausible_wrong_behavior, independent_oracle_basis, boundary_case, cleanup}.

1. Derive the expected result from a contract, hand calculation or independent reference. Name the plausible wrong implementation that would fail this case rather than copying the same algorithm into expected output.

2. Record actual execution separately from the design, including failure diagnostics and preserved state. If the case already passed before a change, call it new coverage rather than proof of a repaired defect. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The test distinguishes the named invariant from a concrete counterexample.
- Oracle provenance and actual execution scope remain independently visible.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
