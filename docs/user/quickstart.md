# Local macOS Alpha quick start

Use the current candidate for trusted local projects on macOS arm64 under the
accepted [SM-01 DEV/MVP scope](../planning/local-macos-mvp-simplification.md).
Keep normal macOS and Codex permissions. No ECC installation, second computer,
VM, additional model API or system Python change is required.

The local candidate requires the qualified CPython 3.14.11 runtime and a reviewed
checkout. Obtain the wheel and its provenance separately. Use the
[published Alpha 3 guide](../user-guide/installation.md) for the public archive.

## Install the exact candidate

Use absolute paths for `AREXON_PYTHON` (the qualified interpreter),
`AREXON_CHECKOUT` (reviewed source), `AREXON_WHEEL` (the reviewed wheel),
`AREXON_APP` (a new, absent installation directory) and `AREXON_PROJECT` (your
trusted project). Its installation parent must already exist and be owned by you.
These are local shell variables, not public settings or credentials.

Use the `daily-local` recipe for a9. Set `AREXON_WHEEL_SHA256` from the receipt
for the exact reviewed wheel. The [qualification report](../reports/sm01-local-qualification.md)
records both the accepted local a9 and later development test artifacts. Match
the digest for your intended artifact because they share a version label.

```sh
shasum -a 256 "$AREXON_WHEEL"
"$AREXON_PYTHON" -I -S -B "$AREXON_CHECKOUT/tools/lifecycle.py" install \
  --wheel "$AREXON_WHEEL" --sha256 "$AREXON_WHEEL_SHA256" \
  --target "$AREXON_APP" --payload-profile daily-local
```

Proceed only when the exact checksum matches. The installer checks the closed
payload recipe and wheel RECORD, fingerprints the runtime and writes admission
records. The subsequent launcher `status` call performs actual C09 application
admission before product code loads. The installer uses no
resolver, pip or external runtime installation. Preserve the prior working app
and runtime as the reference; installation does not replace them.

From the reviewed checkout, use explicit paths without creating global settings.
Export the selected interpreter for the launcher subprocess in this shell only.

```sh
export AREXON_PYTHON
./arexon --app "$AREXON_APP" --project-root "$AREXON_PROJECT" status
./arexon --app "$AREXON_APP" --project-root "$AREXON_PROJECT" library verify
```

The app physically contains 840 original native resources: 360 skills, 90 agent
roles, 120 commands, 150 rules, and 40 each of procedures, templates and workflows.
Verification establishes data integrity and counts, not specialist effectiveness
or agent execution. Optional external intake is separate; ECC is not required.

## Use it with the current Codex task

When the affected paths are known, one command starts the native interactive
Codex CLI using the existing client configuration:

```sh
./arexon --app "$AREXON_APP" --project-root "$AREXON_PROJECT" \
  codex 'Fix the retry cap and add regression tests' \
  --source src/retry.py --source tests/test_retry.py
```

Use the actual project-relative paths. AreXoN prepares one targeted plain-text
packet, passes a private file reference to Codex and removes the packet after
that foreground client exits. The mandatory rules remain in force. The local
selector picks LIGHT, SMART or DEEP. Use `--expanded` for broader advice or
`--without-optional` for mandatory material only. Review and execution follow
existing project and native client rules.

For an already open client, use `auto --inline` with the same task and `--source`
options, then deliver its `prompt` as the task. This route also works with a
native CLI session whose standard input accepts a task. When the scope changes,
request support again with the current paths. Optional `prepare` can materialize
owned guidance and an inspectable job. Read all required instruction pages.

For ordinary interactive Codex startup, see [project-local MCP configuration](codex-project.md).
Codex CLI 0.179.0 negotiated the Lite connection and the session log recorded a
real support call. Effective availability and use depend on the trusted client
configuration and the task. Native Codex can continue if optional support is
unavailable. The [on-demand tools](../development/local-automation.md) are
available through a separately scoped local host.

## Memory, state and measurements

- [Cited project memory](../development/workspace-memory.md) stores explicitly
  supplied facts, not conversation history. The MCP host uses private
  `.arexon-session/` state; exclude it from project publication. Supply the entire
  current source ceiling for retained references. Changed sources invalidate
  dependent facts; saved checksums never restore permissions.
- SQLite task metadata is separate and opt-in through `--state-parent` on
  preparation. Its existing private state parent must be outside the source root.
  Successful model work does not automatically mark a product Task complete.
- [Session monitoring](../development/daily-codex.md#available-measurements)
  records available actual client counters. Observe only the authorized session
  for that job. Cache/reasoning counters are subsets, not extra totals. Missing
  metrics stay UNKNOWN; context bytes are not measured tokens.

## Update, recover or remove

Stop using the app being switched. An update installs a pinned wheel into another
absent directory; it does not overwrite the working reference. Use the existing
[candidate updater](../development/candidate-updates.md) for a reviewed local
config switch and rollback of its latest completed update. Explicit `--app`
users can retain both apps and deliberately select the admitted reference. No
background download or global Codex configuration change occurs.

For another project, keep the same reviewed checkout and pass that project's
explicit root and sources on each invocation. To opt out, open the project
directly in Codex. The one-command path installs no global config, hooks, profile
or project-local Codex registration. If you separately opted into project MCP,
remove only its project-scoped entry in Codex and close that project server.
Preserve project memory and SQLite state until you decide how to retain them.

For SQLite metadata, use the existing `state inspect`, `checkpoint`, `verify` and
`restore` operations in the [operator guide](../development/macos-pilot.md).
Restore into a new owned destination. Cited memory has its own checked previous
generation and explicit recovery API; it is not part of a complete project backup.
Preserve files and operation journals after partial/unknown effects; inspect them
before retrying a write. Neither recovery route promises power-loss durability or
replay of external effects.

After confirming an app is no longer selected or running:

```sh
"$AREXON_PYTHON" -I -S -B "$AREXON_CHECKOUT/tools/lifecycle.py" uninstall \
  --target "$AREXON_APP"
```

Uninstall removes only verified owned payload. Modified/unowned files, project
guidance, facts, context jobs and the reference runtime remain separate. Releasing
a context job frees RAM, not its retained files. See the
[local Alpha scope and remaining limitations](../planning/local-alpha.md).
