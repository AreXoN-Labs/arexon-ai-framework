---
name: template-configuration-precedence-table
description: "Record effective configuration origins across supported layers."
license: MIT
---

# Record effective configuration origins across supported layers.

## Activation

Use when configuration discovery or overrides need a reproducible explanation. Exclude changing system settings to force an assumed precedence. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- setting: {name, semantic_type, supported_sources, required_scope}.
- layers: [{source, supplied_value, observed_effective_value, evidence, invocation_overrides}].
- cases: {omitted, empty, explicit_false, conflicting_layers, unsupported_override, current_decision}.

1. Identify the application's actual discovery and merge rules rather than assuming a common convention. Separate contents read from configuration files from native confirmation of the session's effective behavior.

2. Use owned local examples or available inspection output to substantiate precedence. Leave unobserved command-line or managed overrides unresolved, and keep secret values redacted without erasing the identity of the controlling layer. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- Effective values have attributable sources under explicit invocation conditions.
- Unverified discovery and managed overrides cannot be reported as absent.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
