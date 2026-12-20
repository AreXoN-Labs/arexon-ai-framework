---
name: template-performance-baseline-record
description: "Record a comparable operation baseline including preparation overhead."
license: MIT
---

# Record a comparable operation baseline including preparation overhead.

## Activation

Use when a measured operation needs repeatable performance comparison. Exclude using a single favorable duration as proof of general superiority. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- workload: {task, input_digest, output_correctness, repetitions, order}.
- environment: {runtime, model_if_observed, configuration, warm_state, concurrency}.
- observations: {wall_time, peak_memory_if_measured, context_bytes, native_tokens, failures, preparation_cost}.

1. Keep the user-visible result constant between alternatives and identify changed conditions explicitly. Separate cold preparation, reusable cache state and the actual operation without omitting any from total task cost.

2. Record every attempted run and variability, with units and metric sources. Context bytes are not actual tokens, and unavailable counters must not become zeros in the aggregate. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- Comparison inputs and correctness are equivalent or differences are declared.
- Failures, overhead and unknown measurements survive summarization.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
