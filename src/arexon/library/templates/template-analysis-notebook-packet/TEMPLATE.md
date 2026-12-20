---
name: template-analysis-notebook-packet
description: "Prepare an analysis notebook starter with reproducible inputs, calculations, and claim boundaries."
license: MIT
---

# Analysis Notebook Packet

## Activation

Use when a supplied-data question needs an ordered exploratory analysis artifact. Exclude executing unknown notebooks or installing analysis packages automatically.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {question: text, dataset_identity: digest, population: definition, units: map, access_constraints: list, environment: observed_facts}.

- outputs: {notebook_path: relative_path, ordered_sections: list, transformations: list, exclusion_ledger: path, figures: list, claim_table: path}.

- qualification: {clean_run: result_or_not_run, arithmetic_crosscheck: observation, missing_data: observation, boundary_case: observation, resources: limits, migration: refresh_plan}.

1. Separate data inspection, cleaning decisions, analysis, and interpretation so exploratory choices remain visible. Define missing and zero values before aggregation.

2. Plan a clean execution route and independent arithmetic check. Keep restricted inputs, external dependencies, and causal interpretation outside unsupported claims.

## Acceptance

- Inputs and transformations support a reproducible path to bounded findings.

- Notebook state, exclusion rules, resources, and refresh assumptions remain explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
