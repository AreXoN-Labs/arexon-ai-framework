---
name: procedure-task-context-refresh
description: "Refresh a task packet after source or requirement drift."
license: MIT
---

# Refresh a task packet after source or requirement drift.

## Activation

Use explicitly when an active task receives changed source metadata or requirements. Do not use for reusing stale decisions merely because the user prompt looks similar. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Identify the changed task, source revision, catalog or permission-scope input and preserve the prior packet as historical evidence. Do not treat an old prepared object as current authority.

2. Use the existing WorkflowHost mechanisms in src/arexon/cli/workflow.py; replace_sources updates caller-supplied sources and clears dependent preparation. Supply a current catalog-bound decision through the existing validated workflow.

3. Prepare only the necessary instructions and dependency closure. Keep integrity, read completeness, permission, actual client delivery and observed use as separate properties rather than declaring them all from one digest match.

4. Compare current client_metadata and the explicitly expected plan before acquiring client_packet. Record preparation cost and remaining unknown client-use evidence; retain unaffected valid data where the existing cache supports it.

## Acceptance

- Changed semantic inputs produce a current task and source-bound packet.
- No stale packet or unobserved client delivery is relabeled current success.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
