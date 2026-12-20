---
name: command-library-select
description: "Choose bundled candidates without importing everything. IMPLEMENTED METADATA CLI TEMPLATE."
license: MIT
---

# Choose bundled candidates without importing everything

## Activation

Use when the task needs specialist metadata from the bundled library and current project catalog. Do not install hooks or import the entire library merely to select a candidate.

## Interface status

IMPLEMENTED METADATA CLI TEMPLATE. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Read library metadata and the current project catalog separately. Bundled availability does not imply a skill is already imported into the project or delivered to the client.

2. Choose candidate IDs from the task actual stack and outcome. Preserve dependency closure and give an explicit reason for any agent whose specialized contribution adds value.

3. If a required candidate is absent from the project, record the necessary explicit import as a separate currently authorized action. Do not fabricate a selection against a catalog digest that does not contain it.

```sh
"$AREXON_PY" -I -S -B tools/daily.py --app "$AREXON_APP" --project-root "$PROJECT_ROOT" library list
"$AREXON_PY" -I -S -B tools/daily.py --app "$AREXON_APP" --project-root "$PROJECT_ROOT" discover
```

Variables denote explicit host-provided paths and values, not literal defaults. Run from the Framework checkout using the existing admitted application and retained interpreter; do not infer authority from a template.

## Acceptance

- Candidate selection is grounded in metadata and exact current catalog membership.
- Metadata listing, import, full instruction reading and execution remain separately reported.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
