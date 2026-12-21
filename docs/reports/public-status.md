# Public status and verification

## Version channels

| Channel | Evidence | Scope |
| --- | --- | --- |
| GitHub Releases | [Alpha 1](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.1), [Alpha 2](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.2), [Alpha 3](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.3) | Three published pre-releases. Alpha 3 is the most recent published package. |
| Public baseline for this audit | [`bcb362f`](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/bcb362febeeb7ce22f70d8ca3a9fda78ba63292c) | BP01–BP03 merged. Subsequent verified changes are tracked on [`main`](https://github.com/AreXoN-Labs/arexon-ai-framework/commits/main/). A merge does not publish an archive. |
| Lite development evidence | [PR #19](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/19), [`2e8c49b`](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/2e8c49b8d1fa874731062eb92165c8d2046a335a) | The reviewed evidence for the 840-resource Lite build, including the latest retained local checks. |
| Lite source integration candidate | [PR #21](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/21) | Retained local and scoped hosted product evidence are described below. The live PR records the final checked revision. |
| Historical controlled local macOS arm64 installation | `0.1.0a10.dev0+gf72094e5b0b5`, [rollout evidence](#controlled-a10-follow-up) | Unpublished Lite development wheel. Its rollback target was the earlier a10 installation. The a9 installation was also retained during that rollout. |
| Local macOS arm64 project integration | `0.1.0a10.dev0+g62efc2ab4ec2`, [PI01–PI05 rollout evidence](#performance-intelligence-pi01pi05-local-update) | Unpublished development installation with the PI01–PI04 version retained for rollback. |
| Prior accepted local macOS arm64 installation | `0.1.0a9`, [installation qualification](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/sm01-local-qualification.md) | The accepted a9 installation and a later isolated test build share a version label and have different wheel digests. |

## Controlled local a10 rollout

On 20 December 2026, the retained macOS arm64 runtime admitted the unpublished
development wheel `0.1.0a10.dev0+g8eda4013d72c` built from
[`8eda401`](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/8eda4013d72cb6a8637d27c14d6960ec33b5ff1e).
Its SHA-256 was
`c9bc80eec823a4970f715c9e89a26fe98ae55d97bbd686afb5c91d003a9ab3f0`.
An isolated a9 → a10 → a9 rehearsal restored the previous pointer and
verified startup from a9. The controlled upgrade retained the previous
application and verified the rollback target.

The new application verified 840 bundled resources. The project registry
and cited memory were preserved. A native Codex App Server read-only
check against an existing project exercised support, cited memory and
native operation with unavailable optional MCP. It used zero model turns.
Existing sessions remained running. The local observation does not add
public platform qualification, publisher authentication, interactive model
coverage, or a published release.

## Controlled a10 follow-up

The macOS arm64 installation was updated to
[`f72094e`](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/f72094e5b0b5b0e106f87a9a7a801e4fb0b53db9)
using the unpublished `0.1.0a10.dev0+gf72094e5b0b5` wheel with SHA-256
`52837a859bd90a7f7b900c8f614120d2ff1792fda9f6cd8003282e9c616323ed`.
The isolated C09 update and rollback restored the prior a10 pointer exactly.
The ten adapter files and 840 resource entries were verified. The deployed
update retained project and user data, and new launches were checked in three
existing profiles without starting any model turns. The two session-scoped
profiles kept their settings and received installation-specific bindings.
The delegated profile returned source-cited memory through its existing
search route. Native Codex opened a thread when the optional server was
unavailable.

A separate [controlled memory proof](lite-three-arm-pilot.md#controlled-cited-memory-proof)
establishes model use of current and stale memory status in the isolated
candidate. The [installer readiness record](lite-release-readiness.md) keeps
platform, clean-system and distribution evidence separate.

## Performance Intelligence local rollout

The retained macOS arm64 project installation selected
`0.1.0a10.dev0+g68e9ce3009fc` from the exact PI01–PI04 candidate. The existing
project registry, memory, settings and launchers were preserved. The prior
application remains available to the existing rollback mechanism. Native
configuration and the read-only MCP tool list were checked for an existing
registered project. The Project Manager profile listing and private
Dashboard refresh also ran. No model turn, public release archive or separate
platform qualification was created by this rollout. See
[Performance Intelligence](../development/performance-intelligence.md) for
source coverage and the subsequent PI05 development work.

## Performance Intelligence PI01–PI05 local update

The retained macOS arm64 runtime admitted the unpublished wheel
`0.1.0a10.dev0+g62efc2ab4ec2` from
[`62efc2a`](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/62efc2ab4ec29eb81c48509d6129dbe2004d4bb8).
The checked source tree matches the public merge in
[PR #65](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/65). Wheel
SHA-256: `ef64ca3e81f29b413c11df50a8aca69015260f00365f3d73b63c3ed9259b3116`.

The exact incumbent-to-candidate lifecycle suite passed 22 checks, including
an isolated update, rollback to the exact previous configuration and rejection
of a missing adapter. The local deployment retained the PI01–PI04 application
and verified the production rollback plan without applying it. Post-update
verification admitted the application and its 840 resources.
Three repeated startup checks of the same existing registered project confirmed
native configuration and the scoped MCP tool list. The native CLI version
command also passed. The Project Manager listed 32 profiles after reconciliation.
The private Dashboard refreshed with partial rollout coverage. These checks
establish startup and reporting behavior in the sampled environment.

The direct operator invocation created two control files with modes wider
than the private reader accepts. They remained inside the private application
directory. After confirming their exact receipt hashes, the operator reduced
their modes to 0600. The selector and control bytes were preserved across the
correction. The corrected application and previous rollback application both
passed admission. The reviewed public delivery command already applies a
private umask. This local correction adds no public platform qualification.

[Reading MCP adoption evidence](../development/performance-intelligence.md#reading-mcp-adoption-evidence)
documents the bounded observation and its limits. The
[nine-session comparison](../planning/lite-pre-release-benchmark.md#minimal-screen-for-the-installed-pi01pi05-line)
awaits separate authorization. No new model turns were started for the local
update or diagnostics.

## Guided macOS arm64 delivery

The unsigned development archive `0.1.0a10.dev0+gf572da3aec0b` was built
from `f572da3aec0bfe60c8647a9b579af18a9c86abf2`. Archive SHA-256:
`ec616227e5883220e7598c3c03c6a3b35f498a3805cf742a87bbbba968878010`.
The original PSF package passed native signature and notarization verification.
The contained wheel admitted and verified all 840 resources.

Local Apple silicon rehearsal used empty isolated user directories on an
existing macOS host with retained CPython 3.14.11 and SQLite 3.54.0.
Fresh installation, native Codex CLI 0.179.0 project MCP configuration,
cited memory, passive dashboard creation and refresh, update refusal before
selection when a required adapter was absent, successful update and rollback
with the selected adapter unavailable, and owned application removal passed.
The upgrade fixture used a prior development wheel and the stable manager
from the archive under review. The previous pointer and retained profile,
memory, report and unrelated file bytes were verified after rollback.
No model session or system-wide Python installation was required for the
rehearsal.

This provides local installer evidence. Qualification on a clean macOS
installation, external publisher authentication for the archive, exact runtime
redistribution and notices review, and owner release authorization remain open.
The [installation guide](../user-guide/macos-lite-delivery.md) documents the
current route and trust requirements.

## Download-first closed macOS arm64 candidate

The exact closed-test ZIP, assembled from
`bb9331e43c97c5003698d68cf9e05020c1cd143f`, has SHA-256
`9a4500d7df59f5c3fed1e3222a97fca045b123aa3fb068e23de1369670ef5cc4`.
It contains 25 files, four lifecycle commands, 840 original MIT library entries
and the delivery notices. The default archive contains no Python binaries.
The supplied Terminal bootstrap checks a release-tag-bound archive signature
using an independently provisioned OpenSSH publisher key before extraction.
The local intake rejects missing trust before any download. The live signed
GitHub route remains pending publisher identity and release authorization.

The original PSF package was inspected by component and downloaded through the
exact closed-test command. The run verified its native signature and notarization,
then declined the native Installer prompt. It took 1.70 seconds through refusal.
See the [delivery notices](../legal/macos-lite-delivery-notices.md) for the exact
artifact's redistribution boundary.

An isolated user-home rehearsal on a Mac with a retained runtime measured
3.577 seconds for AreXoN application installation and 1.170 seconds for project
registration and process-scoped Codex setup. These single observations do not
include installing Python, first-time Codex sign-in or human interaction.
Local update took 5.169 seconds and rollback took 3.460 seconds. Owned uninstall
kept the registry, cited memory, dashboard and an unrelated test file.
The installed adapter negotiated MCP and returned support in 1.072 seconds.
Codex CLI 0.179.0 confirmed the effective profile. The separate test home was
signed out of Codex. The model-backed task and full test on a clean macOS
guest remain NOT_RUN.

## Native macOS arm64 setup wrapper

The earlier native build used Apple `pkgbuild` and `productbuild` to wrap
the exact closed-test ZIP in an Installer wizard. The package targets the current user's home and stages
the same 25 files, including its 840-resource wheel. Expansion confirmed
byte-for-byte identity, four executable launchers, the 30 GiB volume guard,
native wizard pages and absence of executable package scripts. Apple's
Installer parsed the product and its selected user-home setup choice.

The native wizard stages the same setup commands. Activation, verified runtime
acquisition and optional Codex setup run in the shared user-space installer
after the wizard. Native Gatekeeper assessment of the unsigned PKG returned
`no usable signature`. The native GUI installation transaction is NOT_RUN.
ZIP and Terminal remain the planned channels without paid Apple membership.
See the [wrapper build procedure](../development/release-artifacts.md#native-graphical-setup-wrapper).

## Isolated PKG lab and verified Codex intake

The previous LAB artifact was excluded from the Finder trial because its
component BOM entered shared home-directory ancestors. The replacement LAB-LEAF
uses a new top-level leaf within the current user's home and the separate
receipt `org.arexon.lite.setup.lab.mac-arm64-leaf-9830064`. Its sealed inner
rehearsal ZIP still pins application source `9830064df819267213cccd0000ef32092df2e764`.

**LAB Finder staging PASS, 2026-12-20 at 21:17:01 UTC.** An operator completed
the native Apple Installer wizard on macOS 27.0.1 arm64 (build `26A434`).
Afterwards, Apple's current-user receipt reported native package version
`0.1.0` and the planned leaf. The same receipt identifier was absent from the
system scope. The installed leaf contained exactly the two expected regular
files. Their bytes matched the pinned archive and note.

| Artifact | Observed SHA-256 |
| --- | --- |
| LAB-LEAF PKG | `124bd980868ebd90f9ab88a4d4d4eb1eb62df24c5da892738bbf8faeb7f8cac3` |
| Installed `LAB.txt` | `2f0fa97995234c139b9d32feb39aa22d854aa49b2f97a5d031c5b5488f4d955e` |
| Installed `REHEARSAL.zip` | `cfadf7781f77bdddac305dc7524574fa8736e8dde353f4e07405afe059c06e20` |

Before and after snapshots matched for the observed active release, memory,
profiles, MCP configuration, launchers, dashboard refresh inputs and protected
home directory metadata. The last process sample before the wizard matched the
post-install sample. The dashboard output was absent in both snapshots. Evidence
covers the inert user-home staging transaction. Product activation, system
dependency installation and graphical product uninstall use separate evidence.

**LAB cleanup PASS, 2026-12-20 at 21:25:35 UTC.** With operator approval,
only the lab leaf was moved to Trash. Both files retained their exact bytes.
`pkgutil --forget` cleared the exact lab receipt from Apple Installer's
user-domain database. Subsequent checks found neither the original leaf nor the receipt in the user or system
domain. The captured protected state and process sample matched immediately
before and after cleanup. The operator independently confirmed both receipt
queries and the original leaf were absent. This closes the isolated LAB trial.
See the [lab procedure](../development/release-artifacts.md#isolated-native-pkg-rehearsal).

An isolated ZIP activation with no Codex on PATH performed the optional
download from OpenAI's original disk image, verified its pinned checksum,
Developer ID and Apple notarization, then verified the four installed terminal
executables. It started Codex CLI 0.179.0 and enabled process-scoped MCP for a
synthetic project. The run took 11.77 seconds through download and application
setup using a retained Python runtime. It wrote no project MCP file or global
Codex configuration, and performed no model turn. Reusing the prepared client
preserves the original layout and rechecks the signatures. A first installation
on a clean macOS guest remains NOT_RUN. Windows and Linux installer qualification
also remains open.

## Dedicated guided macOS arm64 uninstaller

At `f3d8b047eb5f`, the retained macOS arm64 CPython 3.14.11 ran 47
focused uninstall, delivery and project-memory tests. The built ZIP and
the user-home native setup and LAB component BOMs passed the packaging checks.
An isolated HOME and CODEX_HOME exercised the installed uninstall helper with
the extracted setup relocated. The rehearsal covered preview, refusal under an
active installation usage lock, standard removal, reinstall and memory recall,
a digest mismatch refusal, authorized project-data removal, and an update
from the older ZIP followed by rollback and standard removal. The isolated test
used its own synthetic project and did not invoke the native graphical wizard.

A follow-up check expanded the exact product PKG at `f3d8b047eb5f`
(SHA-256 `e065c1b5c51f4d8564de47a5e6af42e0e75d1e1ffe24bc76c9860e3215f37e83`).
All 26 payload files matched the corresponding ZIP's bytes and file modes.
The component PackageInfo named the intended user-home leaf and the
per-revision package identifier. Neither the leaf nor the receipt existed
at preflight. With a separate HOME and CODEX_HOME, the expanded PKG payload
installed the application using retained CPython. Its installed uninstall helper
previewed and removed 92 owned application files, preserving the synthetic
profile and saved memory. This exercise used the command-line helper and did
not invoke Apple Installer or display graphical uninstall dialogs.

A separate host rehearsal invoked the **installed helper's actual GUI**
with retained CPython and disposable HOME and CODEX_HOME. The operator chose
the dialog actions for the expanded product payload at `f3d8b047eb5f`.
Cancellation after the preliminary data choice preserved the selected app and
data. **Remove application** removed 92 owned files and preserved the profile
and memory byte for byte. Reinstalling the same artifact recovered both and
recalled the saved fact. **Remove with data**, after the second dialog's
typed confirmation, removed 92 application files and the five intended
synthetic data files. The unrelated project remained. The action output and
file checks were observed directly. Launch through Finder with the official
Python runtime still needs the clean system trial.

The guided remove-with-data mode retains the installed uninstall entry,
shared dependencies and update records. Full removal of all owned distribution
components, the product PKG Finder transaction, Apple staging receipt cleanup,
clean OS qualification, macOS Intel, Windows and Linux remain open for
distribution. Guided installation uses process-scoped MCP. Native client
history remains outside the uninstaller's removal scope.

### Follow-up installer adapters

The preserved ARM qualification kit has no clean-machine result. The full
macOS arm64 Installer transaction on a clean system is **NOT_RUN**. This does
not gate preparation and cross-assembly of the separate platform artifacts. At `d0664aa7908f`, the five archive targets and
two native macOS PKGs passed assembly and integrity verification. Each archive
carried the same wheel with 840 unique resources. Native setup consent scripts
compiled, and the changed target-aware ARM manifest passed isolated install,
startup and standard removal with the retained runtime. The cleanup tests
cover an existing empty destination and loss of the receipt utility response
after the receipt changes. That evidence uses a synthetic receipt backend and
a real exclusive macOS rename.

The macOS setup commands now collect installation, optional project selection,
optional supported Codex acquisition, vendor Python installation and rollback
consent with native dialogs. The commands still pass the requested operation to
the existing guided lifecycle. Intel has an architecture-specific ZIP and native
PKG layout, with native interpreter checks and no automatic acquisition of the
ARM-only managed Codex components.

New installations started from a production PKG record only the verified
user-home staging leaf. Removal verifies the recorded file inventory and the
native user receipt again before moving that directory to Trash and forgetting
the receipt. Extra files, redirects or receipt drift prevent the cleanup. No
LAB, shared parent, runtime or global receipt is targeted. The native production
receipt transaction still needs an end-to-end run.

The Linux ZIP uses the shared guided lifecycle, including C09 update and
rollback. The Windows ZIP and graphical EXE candidate use the same validated
package and a Windows NTFS selector for update and rollback. The graphical
setup can register a dedicated user-scoped uninstaller in Windows Settings.
Hosted NTFS and build results are recorded separately from clean-system and
interactive Windows Settings qualification. Native Intel and Linux
installation remain **NOT_RUN**.

## Foundation and qualification packages

| Package | Observed delivery and limits |
| --- | --- |
| BP01 | Published Alpha 1. Trusted wheel lifecycle and runtime diagnostics. [Acceptance](bp01-acceptance.md) |
| BP02 | Published Alpha 2. Typed contracts, default-deny grants and a scoped POSIX source backend. [Acceptance](bp02-acceptance.md) |
| BP03 | Published Alpha 3. Explicit hierarchy and inert skill and agent metadata inspection. [Implementation evidence](bp03.md) |
| BP04 | Development project-state, evidence and local storage paths. FILE and SQLite evidence is scoped to the exercised backends and runtimes. [PR #11](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/11) |
| BP05 | Development installed local MVP, bounded context and read-only native pilot. Published Alpha 3 predates this support. [Local MVP evidence](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/sm-01-local-mvp.md) |
| BP06 | Development task transitions and verification bound to review evidence. Live independent-review coverage is partial. [PR #12](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/12) |
| BP07 | Development scoped Git privacy preview and mandatory profile rules. The preview has a finite inventory and scope. [PR #13](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/13) |
| BP08 | Development offline evidence gate for page receipts. Integrated public and multi-platform qualification remains open. [PR #14](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/14) |

## Lite execution

Codex owns task execution, native approvals, instruction precedence and the
conversation. Deterministic local selection delivers bounded text support and
required rules for admitted requests. Project-local MCP exposes optional
support through the client. A simple task can stay on the native path without
a delegated agent or review. If optional support is unavailable, the user
retains a direct native Codex path. Memory is opt-in and uses cited sources
with freshness checks. Passive telemetry reads bounded session observations
without requesting a model turn.

The observed native client was Codex CLI 0.179.0 on macOS arm64. The interactive
MCP connection and observed invocation have separate evidence from the retained
App Server transport checks. Configured availability alone does not demonstrate
use. Effective instruction coverage for unobserved configurations and desktop
GUI qualification remain open. [Daily Codex integration](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/development/daily-codex.md) · [Local project guide](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/user/codex-project.md)

A separate [Claude Code MCP pilot](../user/claude-mcp-pilot.md) observed an
isolated native connection and removal on macOS, with no login or model turn.
A local stdio fixture exercised the scoped tool call. Native model-driven usage
and shared memory remain unqualified.

## Capability register and qualification

The [87-capability research catalog](../research/unified-capabilities/unified-capability-catalog.md)
describes the requirements. The machine-readable files below reproduce the
reviewed Lite development assessment at `2e8c49b`. Later scoped hosted
observations are annotated in the rows they affect. The version channels above
identify what the currently published package contains.

| Assessment | Data | Explanation |
| --- | --- | --- |
| 87 capabilities | [CSV](capability-progress.csv) · [JSON](capability-progress.json) | [Development register](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/capability-progress.md) |
| 104 comparative areas | [CSV](functional-comparison.csv) · [JSON](functional-comparison.json) | [Comparison methodology](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/functional-comparison.md) |

Keep implementation, formal qualification, platform scope and comparative
evidence separate when consuming these records. The values retain their original
scope and unknowns.

The retained macOS scope records PASS for 10 of the 18 SM01_CORE capabilities
(UCF-006, 011, 012, 019, 052, 053, 056, 065, 068 and 069). Eight retain local
limitations. Formal qualification for all 18 and all 36 OPTIONAL_LOCAL
capabilities remains PARTIAL. The [local qualification report](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/sm01-local-qualification.md#retained-macos-qualification-follow-up)
lists observed entry points and unresolved criteria. Public Lite distribution,
publisher signing and broader platform qualification require separate evidence.

The [isolated owner-attested trial](sm01-local-qualification.md#isolated-owner-attested-task-trial) on the development
build from `f4cfce8` confirmed a stale-file refusal without a state write,
then one durable `VERIFIED` transition with a linked human review. The
trial leaves the wider UCF-043 and UCF-060 statuses at PARTIAL.

## Tests and performance

- **Published BP03 smoke.** Verified the released macOS archive against the tag's
  SHA256SUMS and the enclosed wheel against its result manifest. On macOS arm64
  with CPython 3.14.11, isolated install, version, runtime inspection, supplied
  skill listing and uninstall all completed successfully. [Release assets and checksums](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.3)
- **Lite regression.** The retained macOS arm64 run for `2e8c49b` collected 905
  cases with CPython 3.14.11. This includes source and admitted-package checks,
  checks on the current isolated 840-resource build, and the previous-to-current
  lifecycle. Results were 902 passed, three Windows-specific skips and zero
  failures. The earlier 654-resource regression has its own artifact and is
  outside this count. [Retained qualification](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/sm01-local-qualification.md#retained-macos-qualification-follow-up)
- **Protected-main candidate.** An isolated macOS arm64 build of the integration
  tree in PR #21 repeated the 905-case suite with 902 passed, three Windows-only
  skips and zero failures, and verified integrity for all 840 catalog entries.
  In a subsequent retained macOS arm64 run on `ae288a0`, 904 of 907 cases
  passed and three Windows-only cases were inapplicable. The installed daily
  development build and isolated a9 rollback were exercised together.
- **Hosted BP04 recovery.** The previous job supplying SQLite below 3.51.3 had
  51 mandatory macOS skips. Run `50640166096` on `dfb5caa` supplied SQLite
  3.55.0 in isolated hosted runtimes. The Windows BP04 suite passed all 52 state
  cases. Its integrated job still failed after 10 BP02 source-read and 15 BP03
  inventory cases were skipped. The macOS BP04 suite in that run exposed two
  timing failures. This evidence is scoped to the exercised test steps and
  does not qualify public platform packages. [Hosted product run](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/50640166096)
- **Windows source and inventory recovery.** At `1d905b1`, the installed Windows
  job passed 29 BP02 source and policy cases, 24 BP03 hierarchy and inventory
  cases and all 52 BP04 state cases, with zero required skips in those suites.
  The new source adapter requires a trusted in-process host to opt in on local
  NTFS. This result leaves the shipped daily client scope unchanged.
  [Exact Windows job](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/50646045362/job/156276761691)
- **Integrated candidate.** On `d0ab724`, the macOS arm64 retained development
  regression recorded 908 passes and three Windows-only exclusions. All 20
  isolated lifecycle cases passed against the accepted a9 artifact. The
  installed BP01–BP04 hosted matrix passed on macOS, three Ubuntu runtimes and
  Windows. The Windows artifact records BP02 29/29, BP03 24/24 and BP04 52/52
  with no required skips. The protected merge at `ca9774b` used the exact tested
  tree. [Integrated PR](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/21) ·
  [Hosted product run](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/50647496405)
- **Development license inventory.** The installed rights check verifies the 840
  original entries plus admitted metadata and license digests on development
  wheels with a PEP 440 local version label. Project-relative paths keep their
  existing ceiling. External redistribution rights remain a separate check.
- **Local follow-ups.** The cited-memory fixture reduced whole-call median
  elapsed time from 268.5–271.6 ms to 28.6–30.3 ms with 128 matching facts,
  two cited reads and equivalent result bounds. Task verification now exposes
  distinct not-run, blocked and partial outcomes while retaining the nonzero
  incomplete result. The isolated owner-attested trial covers local task
  verification. Its whole-task token and elapsed-time impact was unmeasured. [Cited memory](../development/workspace-memory.md#search-and-reload-cost) · [Task verification](../development/bp06-verification.md)
- **Historical comparisons.** The native comparison observed the 27 planned
  Codex, ECC and AreXoN trial slots under the recorded client configuration. The
  report records excluded observations and measurement limitations. These
  comparisons predate the current installed a9. [Trial report](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/observed-client-comparison.md)

One historical three-session project sequence per arm reported the following
parent-session totals. Metered time included observed setup and save costs and
has a lower bound for first-session setup. The comparison excludes independent
grading time. Child overlap was unresolved. [Continuity benchmark](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/execution-efficiency.md#native-project-continuity-benchmark)

| Arm | Parent tokens | Metered seconds | Fixed checks |
| --- | ---: | ---: | ---: |
| Codex | 2,412,545 | 409.752 | 20/20 |
| Codex + ECC | 2,446,120 | 429.026 | 20/20 |
| Codex + AreXoN Lite | 2,713,757 | 447.474 | 20/20 |

This sample establishes observed outcomes for the specified tasks. General
token savings and speedups remain unverified. Passive totals belong to the
observed sessions and may be UNKNOWN where the client supplies no measurement.
