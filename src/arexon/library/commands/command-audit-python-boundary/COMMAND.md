---
name: command-audit-python-boundary
description: "Audit a Python input boundary beyond its annotations."
license: MIT
---

# Audit a Python input boundary beyond its annotations.

## Activation

Use when external Python values reach a typed domain API. Exclude annotating trusted local variables.

## Preparation

Prepare the task context with `./arexon command command-audit-python-boundary "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify actual external input forms and the operation that could cause an effect. List required distinctions such as absent, null, false and integer zero.

2. Trace runtime validation separately from static annotations. Replace unchecked narrowing or coercion only where it admits a value the public contract actually rejects.

3. Exercise malformed shapes and alternate variants through the caller seam, then run the configured type checker when available. Preserve unsupported checker execution as unexecuted evidence.

## Acceptance

- Malformed external values fail before the protected domain operation.
- Runtime and static guarantees are reported separately.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
