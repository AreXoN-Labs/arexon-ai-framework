---
name: command-inspect-state
description: "Inspect existing owned project metadata. IMPLEMENTED CLI TEMPLATE."
license: MIT
---

# Inspect existing owned project metadata

## Activation

Use to inspect an existing Framework state namespace associated with the explicit project root. Do not initialize, migrate or repair state merely because inspection reports it unavailable.

## Interface status

IMPLEMENTED CLI TEMPLATE. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Confirm the existing state directory and project identity match the current project. Use the already admitted runtime and application rather than a source-only import fallback.

2. Run the read-only inspection and retain the returned metadata status. A missing namespace remains unavailable; do not automatically create a replacement that would hide the missing prior state.

3. Compare any recorded operation status with current evidence before recommending a subsequent action. State metadata inspection does not establish a live native client session or completion of external effects.

```sh
"$AREXON_PY" -I -S -B tools/daily.py --app "$AREXON_APP" --project-root "$PROJECT_ROOT" state inspect --state-dir "$STATE_DIR"
```

Variables denote explicit host-provided paths and values, not literal defaults. Run from the Framework checkout using the existing admitted application and retained interpreter; do not infer authority from a template.

## Acceptance

- Inspection returns the intended project metadata or an explicit unavailable/rejected result.
- No initialization, replay or external effect is inferred from historical state rows.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
