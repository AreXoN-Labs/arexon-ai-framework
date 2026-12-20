---
name: workflow-async-work-cancellation
description: "Carry a Python asynchronous cancellation defect through ownership analysis, bounded repair, and lifecycle review."
license: MIT
---

# Async Work Cancellation

## Activation

Use when interrupted Python work leaks tasks, resources, or late side effects. Exclude a broad concurrency redesign without a reproducible lifecycle symptom.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Freeze a minimal interruption scenario and expected termination behavior. Identify the owner of the operation, spawned work, resources, and effects that may complete after cancellation.

2. Trace cancellation propagation and choose an ownership correction. Distinguish cancellation from ordinary failure and determine whether cleanup can itself be interrupted safely.

3. Implement the assigned seam and test interruption before start, during work, and during cleanup. Bound fixtures so a broken implementation cannot hang the evaluation indefinitely.

4. Obtain an independent lifecycle review of task exits, error visibility, and resource finalization. If the repair hides the original symptom through larger timeouts, return to diagnosis.

5. Return the repair and observed lifecycle evidence with exact runtime conditions. Keep remote cancellation, installed behavior, and untested platforms separate from source-level checks.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- Covered interruption points terminate owned work without orphaned effects.

- The reviewed repair preserves errors and documents unexecuted runtime boundaries.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
