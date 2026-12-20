---
name: template-retrieval-evaluation-packet
description: "Define a retrieval evaluation starter separating corpus coverage, ranking, and answer support."
license: MIT
---

# Retrieval Evaluation Packet

## Activation

Use when a retrieval configuration needs comparable task evidence. Exclude using final queries for tuning or equating retrieval recall with answer correctness.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {corpus_snapshot: digest, query_set: frozen_ids, relevance_guidelines: record, candidate_config: record, baseline_config: record, task_context: text}.

- outputs: {judgments: path, retrieval_runs: paths, metrics: table, failure_taxonomy: map, corpus_gaps: list, recommendation: path}.

- qualification: {judgment_check: observation, missing_document: observation, ranking_failure: observation, duplicate_case: observation, resources: limits, migration: index_transition_plan}.

1. Define relevance and acceptable support before ranking comparisons. Preserve query and corpus versions so missing evidence is not mislabeled as a retrieval defect.

2. Separate tuning, evaluation, and downstream answer tests. Record index rebuild, filter, embedding, and consumer implications before recommending a configuration transition.

## Acceptance

- The starter distinguishes corpus, judgment, ranking, and answer limitations.

- Comparable runs and index-transition needs have explicit evidence and resource scope.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
