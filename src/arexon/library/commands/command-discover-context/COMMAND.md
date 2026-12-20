---
name: command-discover-context
description: "Discover a project instruction catalog. IMPLEMENTED CLI TEMPLATE."
license: MIT
---

# Discover a project instruction catalog

## Activation

Use before choosing project skills or agents for a concrete task. Do not treat catalog metadata as original instructions or a permission grant.

## Interface status

IMPLEMENTED CLI TEMPLATE. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Confirm the project root and admitted application are the intended ones. This action reads the declared guidance catalog, not arbitrary skill directories or global configuration.

2. Run discover and retain the exact catalog digest and candidate descriptions needed for selection. Identify mandatory rows and dependencies without loading every instruction body into the task context.

3. Use the current task model to propose a task-bound selection. If intent or metadata is insufficient, refine the question instead of treating a guessed catalog ID as a confirmed match.

```sh
"$AREXON_PY" -I -S -B tools/daily.py --app "$AREXON_APP" --project-root "$PROJECT_ROOT" discover
```

Variables denote explicit host-provided paths and values, not literal defaults. Run from the Framework checkout using the existing admitted application and retained interpreter; do not infer authority from a template.

## Acceptance

- Output identifies the exact current catalog and available declared entries.
- Discovery alone is not reported as full instruction acquisition, execution or client-use evidence.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
