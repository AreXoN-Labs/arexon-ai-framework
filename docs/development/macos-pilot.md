# Trusted local macOS assisted MVP

The owner accepted [SM-01 S1–S8](../planning/local-macos-mvp-simplification.md).
Use the retained Python3.14.11 on macOS arm64, current platform permissions and
reviewed own code. No second Seatbelt wrapper, VM, service or support response is
required. A platform refusal stops the dependent operation; never retry it through
another executor or widen permissions. Other platforms and public redistribution
remain separate. Historical prerequisites/results remain in [authoring11](../reports/bp05-authoring-11.md).

## Build and qualification

Use absolute interpreter and reviewed tool paths. `<work>` and `<app>` must be
new owned directories; `<backend>` is the retained SHA-pinned setuptools84.2.1
wheel, not a resolver/download. Do not overwrite the reference installation.

```sh
"<python>" -I -S -B "<repo>/tools/ci.py" --work-dir "<work>" \
  --backend-wheel "<backend>" --payload-profile bp05 \
  --qualification-profile trusted-local-macos-v1
```

This builds and tests the explicit BP05 payload with installed BP01–BP04 runners.
Its PASS is limited to those suites. BP05 integration and independent review are
additional required evidence. Required SKIP/BLOCKED/PARTIAL/NOT_RUN cannot pass;
only case/OS/reason combinations in the fixed catalog permit N/A. No Windows/Linux
or distribution qualification follows. Logs and raw reports survive failure.

```sh
"<python>" -I -S -B "<repo>/tools/lifecycle.py" install \
  --wheel "<candidate>" --sha256 "sha256:<exact-hash>" \
  --target "<app>" --payload-profile bp05
```

The exact wheel profile, SHA, RECORD and C09 runtime receipt identify the candidate;
version0.1.0a4 alone does not distinguish it from the historical BP04 artifact.
Uninstall with the existing lifecycle tool. Modified/unowned files are preserved.
Rollback selects the retained unchanged reference; there is no in-place updater.

## Assisted workflow

The reviewed `tools/workflow.py` operator admits an installed app, an absolute
project root, a **separate** private state namespace and exact relative `--source`
paths. State must be outside the source root, with an existing owned0700parent.
This preserves C06's existing separation; no global installation is needed.

stdin is a closed document with `project`, `packet`, `stages`, `proposal` keys.
The existing typed Task/AcceptancePlan/catalog/Instruction metadata form `packet`.
First request `catalog` with `proposal: null`; receive all lightweight metadata
pages and the snapshot digest. The current task model returns a SCOPE_BASED proposal
bound to that digest. The Framework makes no mandatory additional model API call.
Descriptions and proposals are inert data, never grants or executable skill code.

```sh
"<python>" -I -S -B "<repo>/tools/workflow.py" \
  --app "<app>" --root "<project-root>" --state-dir "<private-parent>/state" \
  --source instructions.md --admit-trusted-local --decision-scope "pilot-v1" \
  -- context plan --input - < "<request.json>"
```

Repeat with `task prepare --input - --criteria -`, `task show`, `status task`,
`context show`, `read page`, or `task handoff` using the existing C08 arguments.
Read every ordinal under its exact instruction manifest pin. `--persist-metadata`
explicitly stores Source/acceptance-Artifact/Task metadata through C06 exact
operation grants/CAS. No original instruction body or imported permission is stored.
Multi-record preparation may leave confirmed partial metadata on failure; inspect
state before resuming. An identical record is reused; conflicting content is rejected.
Tasks remain PLANNED; this does not evaluate acceptance checks or mark work VERIFIED.

Selected FILE bytes use C03 anchored no-follow reads and exact digest/size checks.
Before a cached delivery or state action, read and validate the selected files
again. Drift invalidates the current adapter. In-memory host reuse retains the
existing context cache; separate CLI invocations do not claim a persisted cache.
The supplied workflow's scope labels remain conservative; the operator's separate
observations report actual selected FILE acquisition and metadata storage.
C08 pages preserve original bytes; emission, a complete client read, permission and
instruction use remain separate facts. Role guidance does not launch agents.

## Acceptance and comparison

First candidate: all197reference methods, installed52BP04 cases, full BP01–BP03
regression, actual BP05 FILE/state/page/cache/lifecycle negatives and independent
review. Then one real bounded usage-note pilot in this repository. Do not re-tune
the frozen selector or lower its formal95%/100% criteria.

Run the existing27A/B/Ctrials only after equivalent observed model/reasoning,
mandatory guidance, permissions/tools, fixtures, clean conversations and actual ECC
and AreXoN integration are established. Include context selection/preparation in
wall time. Quality/time-only results are allowed; missing real input/output/cache
or child counters remain UNAVAILABLE. No fixture or byte count is a token meter.
`UsageWindow` parses supplied version0.177.4 events but does not authenticate their
transport, baseline/model/child semantics. Unknown effective discovery/turn overrides
must remain explicit; config-file reads cannot establish them.
