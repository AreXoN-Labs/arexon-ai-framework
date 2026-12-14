---
name: command-verify-backup
description: "Verify an explicit metadata snapshot. IMPLEMENTED CLI TEMPLATE."
license: MIT
---

# Verify an explicit metadata snapshot

## Activation

Use before relying on an existing Framework metadata backup for recovery. Do not assume a manifest alone proves snapshot content or authorizes restoration.

## Interface status

IMPLEMENTED CLI TEMPLATE. This is a readable command template, not an installed slash command or automatic tool invocation.

## Procedure

1. Identify the exact snapshot and expected project root. Keep the state namespace explicit because the current adapter constructs a project recovery host before verifying the snapshot.

2. Run verification through the existing state adapter and retain its observed result. A corrupt, incomplete or foreign snapshot must remain rejected rather than being repaired or relabeled silently.

3. Report the verified metadata scope and any platform or runtime limit. Successful verification does not restore authority, activate a project registration or reconcile external work performed after the snapshot.

```sh
"$AREXON_PY" -I -S -B tools/daily.py --app "$AREXON_APP" --project-root "$PROJECT_ROOT" state verify --state-dir "$STATE_DIR" --snapshot "$SNAPSHOT"
```

Variables denote explicit host-provided paths and values, not literal defaults. Run from the Framework checkout using the existing admitted application and retained interpreter; do not infer authority from a template.

## Acceptance

- Verification binds to the intended snapshot bytes and project identity.
- Rejected or unexecuted verification cannot become a successful restore-readiness claim.

## Provenance

Original template, copyright AreXoN Labs, MIT. No upstream text copied. CONTENT_CANDIDATE; described commands are not executed evidence.
