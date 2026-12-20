---
name: command-checkpoint-state
description: "Create a fresh metadata-only checkpoint. IMPLEMENTED CLI TEMPLATE."
license: MIT
---

# Create a fresh metadata-only checkpoint

## Activation

Use when an existing project state needs an authorized owned backup snapshot. Do not overwrite an existing destination or describe metadata backup as whole-project file recovery.

## Interface status

IMPLEMENTED CLI TEMPLATE. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Confirm the existing state namespace, source identity and a new absent destination. Keep the checkpoint outside any path whose ownership or preservation would be ambiguous.

2. Run the existing checkpoint operation, which creates and verifies the owned metadata snapshot. Retain the returned manifest and exact snapshot identity with the current task evidence.

3. Inspect failures and any remaining destination before another attempt. A valid snapshot covers the declared metadata scope only; retained objects, user files and external client effects remain separate.

```sh
"$AREXON_PY" -I -S -B tools/daily.py --app "$AREXON_APP" --project-root "$PROJECT_ROOT" state checkpoint --state-dir "$STATE_DIR" --destination "$NEW_SNAPSHOT"
```

Variables denote explicit host-provided paths and values, not literal defaults. Run from the Framework checkout using the existing admitted application and retained interpreter; do not infer authority from a template.

## Acceptance

- The checkpoint manifest and verified snapshot refer to the current intended project state.
- Existing user content is preserved and metadata-only scope remains explicit in the result.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
