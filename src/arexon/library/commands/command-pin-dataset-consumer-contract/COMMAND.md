---
name: command-pin-dataset-consumer-contract
description: "Pin and test the dataset contract a consumer actually requires."
license: MIT
---

# Pin and test the dataset contract a consumer actually requires.

## Activation

Use when producer records may violate downstream analytical assumptions. Exclude documenting a schema without observing consumer behavior.

## Preparation

Prepare the task context with `./arexon command command-pin-dataset-consumer-contract "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify the consumer version, record grain, required fields and semantic constraints. Separate syntactic validity from units, identity and missing-value meaning.

2. Build representative valid, malformed and future-shaped records against the existing validation seam. Define quarantine versus rejection without silently coercing unsupported values.

3. Execute the consumer boundary checks and retain exact input/contract pins. Report uncovered historical partitions separately from the sampled current records.

## Acceptance

- Incompatible records fail before downstream results are accepted.
- Unknown coverage and semantic assumptions remain explicit.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
