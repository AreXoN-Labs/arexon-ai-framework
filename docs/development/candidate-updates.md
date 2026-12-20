# Offline local candidate updates

`tools/update_candidate.py` implements the local macOS DEV/MVP part of UCF-066.
It reuses the reviewed wheel lifecycle, real C09 admission and `OwnedChanges`.
It does not download software, build Python, invoke pip, modify global Codex or
system settings, or update another running process. Use a trusted checkout,
the retained interpreter, an explicitly pinned wheel and an absent destination.
This is not a public release updater or a signature/provenance verifier.

## Explicit phases

1. `CandidateUpdates(config).discover()` observes the current installed app,
   exact config and latest completed switch. It performs no installation.
2. `prepare_update(...)` verifies the exact wheel SHA-256, closed payload recipe,
   wheel metadata and RECORD, current C09 installation, expected config digest
   and new destination. The plan also pins both the config directory and target
   parent inode identities, plus the exact current app identity. Replacing a
   valid admitted app at the same path does not replace the reviewed baseline.
   `prepare_rollback(...)` verifies the latest recorded
   previous app through C09. Both return immutable, host-bound `CandidatePlan`
   values and perform no writes. `plan.describe()` is review data, not approval.
3. The trusted host reviews those exact values and calls `authorize(plan)` under
   its existing owner authorization. The returned live, nonserializable token
   is usable only with this host and this plan. No JSON approval is accepted.
   This mechanism binds existing authorization to data; it does not authenticate
   a user or grant permissions to model output, receipts or imported data.
4. `apply(plan, authorization)` consumes the token before checking or writing.
   It reacquires the config and revalidates the wheel, installs through the
   existing lifecycle into the absent target, admits the staged app through C09,
   checks the exact candidate entry point in a fresh isolated process,
   pins that installed app's root/admission/receipt identity, reacquires the
   exact reviewed previous app and only then publishes the config switch.
   Failed or interrupted work never reuses a token or automatically replays.

Example for a trusted host, after review of `plan.describe()`:

```python
host = CandidateUpdates(config_path)
plan = host.prepare_update(wheel_path, new_app_path, wheel_sha256,
                           "alpha-local", expected_config_sha256, "update-alpha-2")
review_data = plan.describe()
# Existing owner authorization must cover this exact artifact and destination.
authority = host.authorize(plan)
result = host.apply(plan, authority)
```

The explicit CLI `update` or `rollback` invocation composes the same phases;
the trusted local invocation supplies the host authorization. It is not a
background updater and does not infer approval from config files. For example:

```bash
"$AREXON_PYTHON" -I -S -B tools/update_candidate.py --config "$CONFIG" inspect
"$AREXON_PYTHON" -I -S -B tools/update_candidate.py --config "$CONFIG" update \
  --wheel "$WHEEL" --target "$NEW_APP" --sha256 "$WHEEL_SHA256" \
  --profile alpha-local --expected-config-sha256 "$CONFIG_SHA256" \
  --operation-id update-alpha-2
"$AREXON_PYTHON" -I -S -B tools/update_candidate.py --config "$CONFIG" rollback \
  --expected-config-sha256 "$UPDATED_CONFIG_SHA256" \
  --operation-id rollback-alpha-2 --update-operation-id update-alpha-2
```

The config is an explicitly supplied local host-owned JSON object with an
absolute `app` path. Its other fields are preserved. No config, parent directory
or grants are created by discovery or preparation. Profiles must be closed
recipes accepted by `tools/lifecycle.py` and include the existing owned-change
implementation needed for subsequent updates. The tool does not silently select
the newest wheel or mutate the frozen benchmark application.

## Preservation, receipts and rollback

The existing config must match the caller's exact SHA-256. Controls and their
ancestors are read without following symbolic links; hard-linked controls,
redirected targets and existing destinations are rejected. The staged app is a
new owned install, never an in-place replacement. Both application directories
remain untouched by switching or rollback. The previous config is retained
byte-for-byte in the adjacent bounded `candidate-update.json`, with both app
identities and the expected before/after config. C09 rechecks runtime, loader,
payload hashes, installation receipt and admission before either app is selected.

`OwnedChanges` publishes the receipt first and the config last. The config has a
per-file no-replace publication boundary, preserving a racing owner's file and
the retained original inode. The config name can be briefly absent between
retaining its old inode and publishing its new one; this is **not uninterrupted
reader visibility**, filesystem compare-and-swap, cross-file atomicity or a
power-loss guarantee. Use a quiescent trusted local host and retry only a read
after a missing config; never infer permission to repeat an effect.

Completion requires the exact current receipt/config, root binding and an
`APPLIED` owned-operation journal acknowledging both publications. Matching
after-bytes alone do not prove completion. A repeated completed operation with
identical inputs returns `UNCHANGED`; conflicting IDs, edited controls,
unacknowledged or partial journals cannot cause replay. JSON checksums and
receipts establish consistency, not authenticity against a malicious same-user
writer. Standard macOS/Codex controls and trusted-host scope remain unchanged.

Explicit rollback supports only the **latest completed update** and first
rechecks the recorded previous application against its exact admitted identity.
It restores the exact former config, not project data, remote services, runtime
files or previous external effects. It retains the rejected candidate for
inspection. Removing that candidate is a separate explicit call to the existing
owned lifecycle `uninstall`, after confirming it is no longer selected or in use.

## Failure and bounded scope

`UPDATED`, `ROLLED_BACK`, `UNCHANGED`, `BASELINE` and `VERIFIED` describe exact
local scopes. `PARTIAL` exits 6, validation denial exits 3 and cancellation exits
130 with `UNKNOWN_RECONCILE_REQUIRED` effects. A failure after a staged target
exists reports `PARTIAL` even if admission prevented the pointer switch;
it must not be presented as a validation-only denial with no effects. An
installation or admission failure can leave a new owned staged tree.
Publication failure preserves both app
trees, controls, journal and available backups. Inspection reports `PARTIAL`
without replay. Reconcile under explicit owner review; do not delete journals
or rename an interrupted operation to bypass uncertainty.

Config input is bounded to 32 KiB and 32 top-level fields, receipt to 128 KiB,
wheel to the lifecycle's 8 MiB closed recipe limit. A host accepts at most 16 live
plans. Existing `OwnedChanges` retains its 32-operation cap and journals/backups;
this package does not prune evidence or expand retention. An owner-approved
retention/inspection step is needed before that existing cap is reached.

Actual tests in `tests/test_candidate_update.py` require explicit
`AREXON_BASELINE_APP`, `AREXON_UPDATE_WHEEL` and `AREXON_UPDATE_PROFILE` plus the
retained interpreter with `-I -S -B`. Missing fixtures fail clearly; they are not
skipped or replaced with a source simulation. Tests install only small temporary
owned applications, execute the installed C09 entrypoint, switch, rollback and
uninstall, and exercise owner edits, link rejection, post-approval wheel drift,
live approval, partial journals and process exit codes. They do not execute
Codex, download runtimes or qualify Linux, Windows, public distribution, hostile
same-user concurrency, uninterrupted visibility or power-loss recovery.
