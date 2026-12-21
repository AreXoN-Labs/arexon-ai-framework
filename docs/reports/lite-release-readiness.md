# Lite release-readiness evidence

The current unsigned qualification set contains five ZIPs, two PKGs and one
Windows EXE. The macOS and Linux packages use
[`f72094e`](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/f72094e5b0b5b0e106f87a9a7a801e4fb0b53db9)
as their build revision. The Windows ZIP and EXE use
[`381a75d`](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/381a75d21a5eb8f0d506e56bdcd7d22c3cfa1a71)
from the hosted pull request job. Both commits have Git tree
`e9de2ecaa7df9b8f4fe2ff33217512962ec961d4`. Package manifests retain the
actual build identities. Each wheel retains the same 840 distinct catalog
IDs, and the Windows package payload matches after accounting for the
source-derived version string and wheel metadata.

| Area | Status | Evidence and remaining scope |
| --- | --- | --- |
| Package integrity | PASS | Eight packages verified against their recorded checksums. The 26 distribution files in each expanded PKG match its ZIP, including all setup and uninstall entry points. The Windows EXE contains the exact verified ZIP. |
| macOS arm64 | PARTIAL | The actual candidate ZIP passed installation, a missing-adapter denial before activation, update, rollback, standard removal with data preserved, reinstall with cited memory retained, stale confirmation rejection, and complete removal scoped to owned files. This used an isolated user directory and a retained CPython on an existing Mac. Clean-system and production graphical lifecycle remain NOT_RUN. |
| macOS Intel | NOT_RUN for native lifecycle | PKG and ZIP inventories verified. Native runtime, client and a full graphical lifecycle need an Intel environment. |
| Windows x64 | PARTIAL | [Hosted NTFS lifecycle and EXE self-check](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/50771898388/job/156676398351) passed installation, guarded update, rollback and standard removal with data preserved. Interactive Windows Settings and complete data removal remain NOT_RUN. The installer reports missing or unsuitable Python/SQLite. Automatic provisioning is outside this candidate's scope. |
| Linux x64 | PARTIAL | The [hosted ZIP lifecycle](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/50771898388/job/156676398987) used the equivalent source tree and passed installation and retained standard uninstaller with data preserved. Native client, update/rollback and complete removal were not independently exercised in that run. |
| Linux arm64 | NOT_RUN for native lifecycle | ZIP integrity and the architecture identifier were verified. Native lifecycle needs an arm64 environment. |
| Project support | PASS for the checked local scope | Three existing profiles were verified after the controlled macOS arm64 update without new model turns. [Result and remaining qualification](public-status.md#controlled-a10-follow-up) |
| Dashboard | PASS for local generation | The retained launcher generated a private HTML report against the new selected version. Telemetry coverage stayed PARTIAL. Cached input remains a subset of input and unknown values retain their own representation. |
| Benchmark preparation | PASS for offline intake | The [protocol](../planning/lite-pre-release-benchmark.md) defines the acceptance checks. One [controlled memory proof](lite-three-arm-pilot.md#controlled-cited-memory-proof) confirmed delivery and use. Comparative memory and the full model comparison remain open. |
| Public release | BLOCKED | Publisher identity, detached artifact authentication and clean-system workflow checks remain separate gates. The release channel requires owner approval. |

The shared Codex setup regression checks that generated TOML and the native
session override contain only the AreXoN MCP server and preserve unrelated
settings. The local Codex 0.179.0 strict parser accepted the approved config
after removal of the ignored `[approval]` table. This is a configuration
compatibility observation and does not change the platform lifecycle statuses.

## Automatic Codex integration candidate

Status: **PARTIAL**. The first-release onboarding contract in [PR #54](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/54)
requires the entire user journey on each advertised target. The shell adapter
keeps the existing native approval and project trust requirements. It checks
trust before starting the unchanged native executable. When trust is granted
inside that first native session, enrollment can be picked up on its next
ordinary launch.

| Target | Scoped evidence |
| --- | --- |
| macOS arm64 | **PASS** for the isolated ZIP rehearsal on an existing Mac. Existing checkout and empty directory registered after explicit native trust was present. A launch from a checkout subdirectory and the `resume --last` preparation route were exercised. An untrusted directory and an override-bearing launch produced no local registration. Native Codex 0.179.0 reported the scoped MCP server. The server negotiated and listed `arexon_support`. The two profiles appeared in the manager and Dashboard. |
| macOS Intel | **NOT_RUN** for the automatic journey. |
| Linux x64 | POSIX adapter present. Full native Codex and installer journey **NOT_RUN**. |
| Linux arm64 | POSIX adapter present. Full native Codex and installer journey **NOT_RUN**. |
| Windows x64 | **BLOCKED** for automatic enrollment. The Windows installer lifecycle has separate historical evidence. A held NTFS project scope and focused regressions are available. The candidate writer and PowerShell opt-in require a physical qualification. |

Windows project registry reads and writes now have a candidate private NTFS
backend using the same checked atomic file publication as the installer
selector, with separate locks. The installer selector and rollback format
are unchanged. Hosted Windows regressions cover the new registry scope.
The qualification candidate adds a private NTFS project MCP writer and an
explicit session-scoped PowerShell route for ordinary Codex startup at the
exact project root. [Physical Windows qualification](../user-guide/physical-windows-qualification.md)
is outstanding. [Clean graphical macOS qualification](../user-guide/physical-macos-qualification.md)
remains a separate acceptance step.

The macOS behavioral rehearsal used the unsigned ZIP from `62c7876`,
SHA-256 `e4211abd90c2749c81cee749a4312594b4e1f67133c8710e394e7703cb9ce97a`,
containing the 840-entry catalog and eight 105-entry shards. It ran with
retained CPython 3.14.11 and a synthetic user directory. The base-to-candidate
update and rollback preserved the registry, a memory data canary and user
Codex configuration. Two standard removals preserved the registered profiles
and left native Codex available. Preparation of the two first eligible
launches took 1.916 s and 1.763 s in that rehearsal. Those durations describe
local enrollment and native probes. No model was invoked.

Clean OS setup, Finder setup with automatic opt-in, real TUI conversation
resume through a shared daemon, and complete removal of automatic project
bindings remain release-gate checks. See the [user guide](../user/codex-project.md#installer-opt-in-development-candidate).

### Native startup and shared server follow-up

An operator opened an empty standalone directory on macOS arm64 with ordinary
`codex` (CLI 0.179.0). Codex started without a trust prompt. The project was not
registered and `/mcp` did not show AreXoN. A fresh native stdio connection
and a read-only request to the active shared server both showed no exact
project trust, no AreXoN MCP server and no effective legacy `approval`
key for the directory. A read-only native App Server connection received a
retained startup warning about the removed setting. The project, trust
settings and daemon were left intact.

A separate macOS arm64 ZIP rehearsal at `899cc46` showed INACTIVE in an
empty unmarked directory and in a new Git checkout. Only the checkout
offered native trust. The operator accepted it in Codex and reopened the
same folder. The first terminal output showed ACTIVE and the registry
contained one enabled native profile with memory off. No AreXoN enrollment
command or model message was needed. This verifies the isolated startup
journey; full clean-system acceptance still requires its own test.

A synthetic native Unix App Server session explicitly resumed a known
thread and returned `arexon_support` in the native MCP inventory.
Rehydration of earlier messages was not visible, so conversation-content
restoration remains **NOT_RUN**. No model turn ran.

The clean-system sequence now requires both empty unmarked folder startup and a
separate native trust-and-reopen trial. Record the startup notice before any
model turn. Check exact native configuration admission and the owned MCP
handshake before accepting an ACTIVE status. Keep this trial separate from
an installer fixture that seeds trust in advance.

### PKG metadata privacy

The two macOS PKGs at `367efc78` matched the logical files in their verified
ZIPs. Each component payload also carried AppleDouble entries containing
`com.apple.provenance`. Each observed value occupied 11 bytes, and the same
opaque value appeared in both packages. The inspection found no path or
cleartext identity in those values. That observation does not authorize
redistribution of a build-host correlation identifier. The publication
checker flags these entries without logging the values.

Two unsigned replacement wrappers built locally from the reviewed
`b832534` ZIPs passed the metadata scan. Independent extraction checked zero
AppleDouble entries, 28 files matching the respective ZIP in bytes and mode,
six expected directories, normalized ownership, a current-user-only target,
and no installer scripts. These checks cover archive structure and privacy.
Clean-system installation and publisher authentication remain release gates.

## Observed performance

On the retained CPython 3.14.11 MacBook, the same two-day scope admitted 326
native session headers before and after bounded date discovery. Directory scans
fell from 123 to 4, with 326 log opens in both versions. Seven header-only runs
at each revision gave median wall times of 3.174 s and 3.053 s, and median CPU
times of 3.124 s and 3.042 s. These warm local observations support the directory
work reduction. They do not establish end-to-end speed or token savings. Full
rendering collects separately and active session counters can advance between
runs.

Three isolated starts from the verified macOS arm64 ZIP had a median startup of
0.894 s. For the specific synthetic task in each tier, the median read-only
support invocation was 1.091 s (LIGHT, 12,901 bytes, nine instructions), 1.057 s
(SMART, 11,173 bytes, eight instructions), and 1.091 s (DEEP, 12,929 bytes,
nine instructions). These measurements include startup and admission. Context
length follows the task and mandatory instructions; tier cost is not a fixed
ordering. A separate local MCP process negotiated and returned support in
1.078 s. No model was started. SQLite 3.54.0 was present. A small isolated query
and process peak RSS were measured privately and do not establish memory or
SQLite performance across projects.

## Remaining release gates

The [first-release onboarding contract](../planning/lite-public-delivery.md#first-release-onboarding-contract)
requires one installer opt-in plus Codex's native trust and approval decisions.
The [complete clean-system path](../planning/lite-public-delivery.md#clean-system-acceptance-sequence)
is NOT_RUN against that contract on macOS arm64, macOS Intel, Windows x64,
Linux x64 and Linux arm64. Existing packaging and lifecycle evidence keeps
its original scope.

In an isolated macOS arm64 fixture, Codex CLI 0.179.0 exposed exact-folder
trust through native `config/read`. An untrusted or unspecified folder did
not load the project configuration. A separate local enrollment after
the exact-trust check registered `arexon_support` with memory off. Native
MCP status listed it in the already-open thread, a new thread and the same
synthetic thread resumed through a fresh App Server connection. A test
history item remained in the rollout, although the thread-read view did
not return that item. Native startup also succeeded when a separate
optional server could not start. No model turn was used. This evidence
covers MCP listing and native startup in that fixture. Installer
automation, native hook execution, model invocation and preservation of
representative user histories remain separate acceptance tests.

See the [distribution checklist](../planning/lite-public-delivery.md) and the
[platform installation guide](../user-guide/portable-lite-delivery.md). Select
which platforms to offer according to their exact evidence. Before publication,
verify signed manifests and the selected trust anchor, actual dependency and
Codex discovery in clean hosts, uninstall and rollback coverage, and the first
native client session. Keep missing platform trials labelled NOT_RUN. Separate
approval is required for model sessions and for the official tag and release.
