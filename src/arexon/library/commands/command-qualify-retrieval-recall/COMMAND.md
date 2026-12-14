---
name: command-qualify-retrieval-recall
description: "Qualify required-evidence recall and excess retrieved context."
license: MIT
---

# Qualify required-evidence recall and excess retrieved context.

## Activation

Use when a context retriever may omit required evidence despite small outputs. Exclude treating context-byte reduction as actual token or quality savings.

## Preparation

Prepare the task context with `./arexon command command-qualify-retrieval-recall "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin the corpus, task set and independently defined required evidence. Preserve mandatory instructions and dependency requirements separately from optional helpful context.

2. Run the actual available retrieval path and compare selected identifiers to the expected set. Measure omitted requirements and unnecessary items as distinct errors.

3. Exercise changed source identities, ambiguous tasks and warm-cache reuse. Report selection overhead and unavailable token counters without substituting scripted answers for model decisions.

## Acceptance

- Required-evidence omissions and excess context have explicit denominators.
- Cache correctness and actual execution scope remain independently observable.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
