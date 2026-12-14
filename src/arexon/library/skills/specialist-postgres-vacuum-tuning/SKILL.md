---
name: specialist-postgres-vacuum-tuning
description: "Diagnose PostgreSQL maintenance pressure from transaction age, dead tuples and workload evidence."
license: MIT
---

# Postgres Vacuum Tuning

## Activation
- Use when table maintenance or transaction-age growth is an observed operational problem.
- Do not use for routine query tuning with no maintenance evidence.

## Procedure
1. Measure table and index growth, transaction age, write rate and available maintenance observations on the actual server. Distinguish stale statistics, dead-tuple accumulation and long-lived snapshots before changing settings.
2. Identify blockers such as long transactions, replication feedback or insufficient maintenance capacity. Correlate changes over time rather than treating one estimated dead-tuple count as exact physical waste.
3. Compare a scoped tuning or maintenance plan against IO, locking and availability constraints. Rehearse invasive operations on an approved fixture; do not rewrite a live table or change global settings as an incidental diagnostic step.
4. Observe the relevant maintenance outcomes and application workload after a justified change. Report estimates separately from measured reclaimed space or query improvement. If the root cause remains an old transaction or unavailable capacity, expose that dependency rather than masking it with aggressive scheduling.

## Acceptance
- The diagnosis distinguishes the observed maintenance mechanism and its blocking conditions.
- A scoped change is evaluated against application availability, resource use and actual maintenance progress.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
