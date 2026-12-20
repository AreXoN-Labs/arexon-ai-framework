---
name: command-usage-review
description: "Inspect real counters for a known observed session. IMPLEMENTED CLI TEMPLATE."
license: MIT
---

# Inspect real counters for a known observed session

## Activation

Use when an existing session log and Framework job can provide actual usage evidence. Do not launch a new model session or infer tokens from context bytes.

## Interface status

IMPLEMENTED CLI TEMPLATE. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Identify the exact existing thread, session log and owned job manifest. Ensure the current host permits reading that log and avoid copying prompts or private data into public summaries.

2. Run observe with a new owned output path. Review linkage assurance: caller-supplied identity alone does not establish that the job context was used by the observed client session.

3. Report available input, output, cached and reasoning counters using their actual scope. Keep missing counters unknown, preserve errors and distinguish preparation time from observed session duration.

```sh
"$AREXON_PY" -I -S -B tools/daily.py --app "$AREXON_APP" --project-root "$PROJECT_ROOT" observe --thread "$THREAD_ID" --session-log "$SESSION_LOG" --job "$JOB_DIR" --output "$NEW_USAGE_JSON"
```

Variables denote explicit host-provided paths and values, not literal defaults. Run from the Framework checkout using the existing admitted application and retained interpreter; do not infer authority from a template.

## Acceptance

- Reported counters are observed values with explicit session/job linkage assurance.
- Unavailable metrics remain unknown and selected instruction bytes are not presented as measured token savings.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
