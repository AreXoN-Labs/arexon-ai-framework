---
name: specialist-batch-orchestration
description: "Coordinate a batch data DAG with explicit input readiness, retry and completion semantics."
license: MIT
---

# Batch Orchestration

## Activation
- Use when a batch workflow has dependent datasets and partial-failure paths.
- Do not use for an automatically enabled background service or general agent scheduler.

## Procedure
1. Model tasks by their observable inputs and publication effects. Distinguish a missing prerequisite from a runnable task and separate data availability from the successful exit of an upstream process.
2. Define operation identities, retry eligibility and owned outputs for each node. A retry should reuse the logical batch identity only when inputs and effects match; unknown publication state requires reconciliation instead of automatic replay.
3. Bound concurrency and resource reservations around the actual storage and compute constraints. Reserve required validation and reconciliation work before optional acceleration, and keep failed or cancelled nodes visible in the run summary.
4. Run fixtures with a failed branch, a late prerequisite and an interruption after output publication. Verify that descendants do not consume incomplete data and that resuming an unaffected branch does not duplicate already completed effects.

## Acceptance
- Dependent tasks start only after their declared input versions are ready and valid.
- Interrupted and failed branches retain explicit state while completed output effects are not blindly repeated.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
