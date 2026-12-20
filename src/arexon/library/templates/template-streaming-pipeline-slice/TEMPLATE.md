---
name: template-streaming-pipeline-slice
description: "Define a streaming pipeline slice with temporal, duplicate, and replay contracts."
license: MIT
---

# Streaming Pipeline Slice

## Activation

Use when an event pipeline needs a bounded project starter. Exclude starting brokers or assuming exactly-once processing.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {event_schema: record, source_identity: text, event_time: field, arrival_examples: list, retention: duration, consumers: list}.

- outputs: {stages: list, partition_key: definition, dedup_key: definition, watermark_policy: record, sink_effects: list, implementation_paths: list}.

- qualification: {out_of_order: observation, duplicate: observation, replay: observation, late_correction: observation, resources: limits, migration: state_transition_plan}.

1. Separate event chronology, ingestion chronology, and source correction. Choose finality and late-data behavior consistent with retained state and downstream commitments.

2. Define replay safety at each effect boundary and document when a fresh rebuild is necessary. Resource and backlog assumptions must match the intended workload.

## Acceptance

- The starter specifies event identity, time, finality, and replay behavior.

- Acceptance covers duplicates, late correction, sink effects, and state migration.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
