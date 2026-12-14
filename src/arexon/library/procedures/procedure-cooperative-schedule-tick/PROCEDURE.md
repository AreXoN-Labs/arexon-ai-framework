---
name: procedure-cooperative-schedule-tick
description: "Advance an explicitly enabled cooperative schedule without a hidden service."
license: MIT
---

# Advance an explicitly enabled cooperative schedule without a hidden service.

## Activation

Use explicitly when the host opts into scheduled execution of registered local actions. Do not use for claiming an in-memory scheduler is a durable background daemon. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Use Scheduler with EventHooks from src/arexon/workflows/automation.py and caller-supplied project scope. Register trusted code actions and add owned jobs with deliberate due times; jobs remain disabled until enabled.

2. Call tick with the actual explicit clock value from the host loop. Preserve each generated operation identity and observe its reported state rather than interpreting dispatch as completed work.

3. For a live pending action or guard, resolve its real HookResult through the corresponding EventHooks API, then use Scheduler.observe on the same job. Do not replay completed callbacks or restart an unknown restored operation.

4. Inspect reports and cancel no-longer-required jobs explicitly. Treat snapshots as caller-managed metadata; restored unknown work needs reconciliation and must not silently resume as an approved durable replay.

## Acceptance

- Enabled due jobs advance with stable operation identities and observed outcomes.
- Pending and restored unknown states cannot become success through blind redispatch.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
