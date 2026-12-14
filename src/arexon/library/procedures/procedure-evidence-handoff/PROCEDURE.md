---
name: procedure-evidence-handoff
description: "Transfer resumable work without restoring authority. Use when another worker or session must continue a bounded task."
license: MIT
---

# Transfer resumable work without restoring authority

## Activation

Use when another worker or session must continue a bounded task. Do not serialize permissions, secrets or a whole private instruction history into the handoff. Blueprint only; current authority still applies.

## Procedure

1. Identify the current goal, exact changed artifacts and last genuinely completed acceptance. Separate active work from historical success and list owner decisions that still apply to this project.

2. Collect the smallest relevant evidence references with digest, scope and outcome. Keep tests not run or blocked explicit rather than rounding them into an optimistic completion percentage.

3. State resource ownership and operation completion uncertainty. A saved receipt is historical data; the next worker must establish current bytes and authority before any effect or replay.

4. Provide the first concrete next action and its prerequisites. Avoid copying unrelated code, global configuration or private cross-project details merely to make the handoff feel comprehensive.

5. Let the recipient verify source identity and required instructions before continuing. Invalidate stale context when the task, artifact or governing instruction source changed.

## Acceptance

- The recipient can identify the first unresolved dependency without repeating completed investigation.
- Handoff evidence preserves unknown outcomes and cannot be mistaken for current permission or durable external recovery.

Keep phase inputs, artifact IDs and observed outcomes in the existing task record. Block only dependent work.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; execution and qualification remain separate.
