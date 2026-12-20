---
name: command-prepare-context
description: "Prepare exact selected instruction frames. IMPLEMENTED CLI TEMPLATE."
license: MIT
---

# Prepare exact selected instruction frames

## Activation

Use after a model decision has selected relevant project guidance for the exact task. Do not combine a catalog selection with an unrelated explicit instruction list.

## Interface status

IMPLEMENTED CLI TEMPLATE. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Save a decision with exact catalog_digest, task_digest, skills, agents, confidence and reason. Use task UTF-8 bytes for the task digest; preserve mandatory entries and dependencies.

2. Choose a new owned output directory and run prepare. The current adapter supports declared MIT project guidance; do not relabel another license to satisfy the flag.

3. Read context.json and every returned original frame. Reconcile source digests and complete reading, then perform only the stated task under current host authority.

```sh
"$AREXON_PY" -I -S -B tools/daily.py --app "$AREXON_APP" --project-root "$PROJECT_ROOT" prepare "$TASK" --selection "$DECISION_JSON" --guidance-license MIT --output "$NEW_JOB"
```

Variables denote explicit host-provided paths and values, not literal defaults. Run from the Framework checkout using the existing admitted application and retained interpreter; do not infer authority from a template.

## Acceptance

- Preparation succeeds for the current task/catalog or rejects drift explicitly.
- All selected frames are read; preparation is not mistaken for an independently observed native-client invocation.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
