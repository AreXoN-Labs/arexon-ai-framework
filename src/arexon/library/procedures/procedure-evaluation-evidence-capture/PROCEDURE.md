---
name: procedure-evaluation-evidence-capture
description: "Capture bounded evaluation results with genuine timing and usage provenance."
license: MIT
---

# Capture bounded evaluation results with genuine timing and usage provenance.

## Activation

Use explicitly when an explicit task run needs comparable acceptance and performance evidence. Do not use for claiming real model or tool execution from a synthetic fixture. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Define required cases and source/environment versions for CaseEvaluator in src/arexon/performance/evaluation.py. Keep an unexecuted case visible rather than reducing the required set after seeing failures.

2. Record local operations with LocalTrace using actual observed wall time and status. Label synthetic OfflineFixtures as fixtures; their fixed responses do not prove a native provider, external tool or production task ran.

3. Use UsageLedger in src/arexon/performance/accounting.py for available native counters with attempt, epoch and sequence identity. Preserve unknown counters and avoid summing parent-inclusive observations with the same child usage again.

4. Export bounded sanitized evidence and evaluate completeness against the original requirements. Include preparation and selection overhead where measured, then separate case quality from source qualification, platform support and any unsupported cost estimate.

## Acceptance

- Required cases and failed or missing observations survive aggregation.
- Actual counters and fixture responses are never mislabeled as one another.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
