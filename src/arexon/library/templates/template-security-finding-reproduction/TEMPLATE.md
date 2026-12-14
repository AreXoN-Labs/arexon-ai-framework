---
name: template-security-finding-reproduction
description: "Record an inert security reproducer and its enforcement boundary."
license: MIT
---

# Record an inert security reproducer and its enforcement boundary.

## Activation

Use when a bounded security finding needs actionable repair evidence. Exclude storing real secrets or authorizing live exploitation through a report. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- scope: {authorized_resource, protected_asset, principal, entry_point, artifact_digest}.
- reproducer: {synthetic_input, required_state, observed_effect, expected_rejection}.
- disposition: {mechanism, severity_basis, fix_owner, regression_case, residual_scope}.

1. Capture the minimum facts needed to reproduce the actual mechanism using owned inert fixtures. Keep sensitive source values out of the report and distinguish observed impact from a hypothetical extension.

2. State whether rejection occurred before or after a protected effect. Attach the repaired artifact and valid neighboring case only after they were observed, preserving untested entry points as unresolved. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The finding identifies an observable enforcement failure and bounded reproducer.
- Repair evidence does not imply historical exposure or all-path coverage is resolved.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
