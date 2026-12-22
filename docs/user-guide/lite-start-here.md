# Start using AreXoN Lite

AreXoN Lite supplies local, optional support to Codex. Codex owns task
execution, conversation history, approvals and sandbox policy. Lite selects
from one shared library of 840 resources and delivers a bounded text packet
for the current task. See the [architecture and evidence](../architecture/arexon-lite.md).

## Choose the installation for your system

| What you have | Start here |
| --- | --- |
| A published GitHub archive | [Verify and install the published Alpha](installation.md). The published BP03 package precedes Lite. |
| A reviewed Lite candidate for macOS arm64 | [Guided ZIP, Terminal, updates and removal](macos-lite-delivery.md). This guide also explains the graphical PKG trial and its qualification limits. |
| A reviewed Lite candidate for macOS Intel, Windows x64, Linux x64 or Linux arm64 | [Platform-specific installation and removal](portable-lite-delivery.md). The archive, prerequisites and verification scope differ by platform. |
| A reviewed source checkout and exact local wheel for macOS arm64 | [Local install, quick start and rollback](../user/quickstart.md). |

Use the instructions and verification material for the exact artifact. Keep
the previous installation until the new one passes its checks. Standard Lite
uninstall preserves user data where documented. Review the removal preview
before choosing any complete-removal option. Check the [qualification record](../reports/lite-release-readiness.md)
before relying on installer features in a production environment.

## Open your first project

The steps below describe the current preview. Installer-led automatic
integration is tracked separately in the
[first-release onboarding contract](../planning/lite-public-delivery.md#first-release-onboarding-contract).

1. Open a terminal in a project you recognize, for example
   `~/work/sample-notes`, and start Codex. If Codex asks whether to trust
   it, review the project and decide in the native client.
2. Follow [project-local setup](../user/codex-project.md#connect-one-project)
   or the opt-in [startup discovery preview](../user/codex-project.md#native-project-discovery-preview).
   Review the discovery hook in `/hooks` before using it. In CLI 0.179.0 a
   standalone directory may need its own trust decision. To skip integration,
   ignore the discovery suggestion and keep using Codex.
3. Use `/mcp verbose` to check availability. A listed tool can be available
   without having been used. Native Codex can complete straightforward tasks
   independently and keeps the normal approval process for tool calls.

For routine work, use Codex as usual. A new Codex process in a trusted,
eligible project can discover the optional AreXoN skill. Use it when the task
benefits from specialist guidance or earlier decisions. If project memory is
enabled, `arexon_memory_read` can retrieve cited decisions and check whether
their sources are still current. Writes use the separate memory tool and the
native approval process. The [Dashboard measurement guide](../development/performance-intelligence.md#reading-mcp-adoption-evidence)
explains how to interpret startup availability and recorded tool use.

## Manage project profiles

Use [the central project registry](../user/codex-project.md#one-local-registry-for-several-projects)
to enroll a directory, launch Codex, review the active profile, or disconnect.
An individual terminal shortcut should call the same registry launch command
with a stable profile ID. Use a project-local MCP entry for ordinary native
launch and resume. Stay within the project ownership checks when editing
integration settings.

Use [project directory recovery](../user/codex-project.md#missing-moved-and-restored-directories)
for an unavailable path, a same-directory move, or safe removal of a registry
entry. A copy with the same name is a separate project.

## Use support when it helps

- **LIGHT** supplies compact guidance when a focused task needs help.
- **SMART** selects optional material for a standard task with relevant context.
- **DEEP** makes wider specialist guidance available for a more involved task.

Ask for support again when the request or relevant project scope changes.
The active connection can reuse catalog validation while rechecking selected
resources. Memory still checks its cited files before it returns current facts.

The [local quick start](../user/quickstart.md#use-it-with-the-current-codex-task)
explains automatic selection and explicit expanded support. The
[memory guide](../user/codex-project.md#maintain-a-short-source-cited-local-memory)
shows how to save and recall facts with sources. Memory is optional. A changed
or unavailable source prevents its stale content from being offered as current.

## Review the Performance Dashboard

Open the [Performance Dashboard](../user/codex-project.md#one-local-registry-for-several-projects)
and refresh to load the selected UTC capture and current projects. Look under
**Sessions** for task and MCP observations. **Performance** shows the recorded
token breakdown and the cost of the local report refresh. Current integration
availability and observed tool calls appear separately. A gap explains which
source evidence is missing. The [measurement reference](../development/performance-intelligence.md)
describes the scope of each metric and the local cache. Keep local exports
private. The monitor uses no model requests. Refresh reuses unchanged observations
while the log and registered directories still match. A fresh registration
causes the relevant history to be checked again.

## Troubleshoot and return to Codex

- Missing MCP entry after enrollment? Verify the exact folder's native trust
  and reopen or refresh the client as described in the
  [discovery guide](../user/codex-project.md#native-project-discovery-preview).
  An empty directory without a project marker may open without a trust prompt.
  Codex can work there while automatic AreXoN enrollment remains deferred.
  When the directory becomes a project, approve its exact scope in Codex and
  open it again with ordinary `codex`. Do not trust a parent folder just to
  enroll an unrelated project.
- Tool state unclear? Check `/mcp verbose`, including the registered tool list
  and runtime connection status.
- Need a native session? Use the
  [disconnect and recovery procedure](../user/codex-project.md#disconnect-and-recover).
  An existing Codex conversation remains available through Codex resume.
- Need to report an issue? Include the public build identifier, platform and
  minimal synthetic reproduction. Keep real session logs, registry data and
  local configurations private. [Security reporting](../../SECURITY.md)


## Refresh the Performance Dashboard

Use the installed manager's Dashboard option to regenerate the private report.
Where an **AreXoN Performance Dashboard.command** shortcut is supplied, opening
it refreshes the report using the selected local release and opens it in your
browser. During a runtime switch or an overlapping refresh, the desktop
shortcut can show the last complete report. Open it again after the operation
finishes. Use the project and date controls, select a table heading to sort, and
expand detailed measurements as needed.

A **≥** value is the confirmed minimum for an incomplete selection. The
adjacent coverage shows how many captured sessions supplied that measurement.
Auto-reviews and subagents retain their individual scope. The
[measurement guide](../development/performance-intelligence.md#dashboard-totals-and-refresh)
explains token accounting, cache and remaining telemetry limits.


### Use indexed history

The Performance tab includes UTC calendar views of the indexed history and a
separate comparison of sessions grouped by start date. Choose a project and a
preset such as Today, Last 7 days or All indexed history. The overview keeps
recent session counters and scope unchanged. History shows availability across
native sources separately from measured sessions. An interval whose endpoint
dates differ remains unassigned. Rollback preserves the local history file.

Refresh keeps using the same installed Dashboard entry. To extend the index,
use a supported local dashboard command with an explicit bounded batch,
such as `dashboard -- --history-step 50`, then repeat as required. The exact
entry point is the installed delivery adapter. Indexing compressed rollouts
requires a Python interpreter that includes the optional standard Zstandard
module. An ordinary refresh can read the existing index with the selected
Framework runtime even when that runtime lacks the archive decoder. The
report lists read limits, unavailable archive formats and duplicates. Keep the
report, projection cache and SQLite index private.
