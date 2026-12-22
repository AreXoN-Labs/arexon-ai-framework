# AreXoN AI Framework — Development Roadmap

Status: Alpha. BP01–BP03 have published pre-releases. The Lite development and
local macOS qualification evidence includes work across BP04–BP08. See the
[public verification record](docs/reports/public-status.md) for channel,
revision, package and platform boundaries.

The branch following the accepted local a9 uses `0.1.0a10.dev0` for unpublished
builds. The integrated hosted BP04 matrix passed on `d0ab724`. The next
pre-release depends on exact artifact and platform qualification, preserved
local rollback, independent review and separate publication approval. Public
platform installers still need authenticated runtime and lifecycle checks.
The [controlled local a10 rollout](docs/reports/public-status.md#controlled-local-a10-rollout)
verified the local development package and a9 rollback path. The next
distribution milestone is a working public Lite installer.
The [local rule-validation measurements](docs/reports/lite-efficiency-evidence.md#unchanged-rule-graph) guide further work on
catalog preparation. The [Performance Intelligence implementation](docs/development/performance-intelligence.md)
projects available native task and tool timings. Model-only timing and validated
per-task token attribution remain separate follow-up work.
PI03 and PI04 add measured local selection reuse and scoped read improvements.
PI05 adds faster catalog validation and scoped Dashboard header reuse.
Native retention of the new MCP timings remains a separate qualification gate.
[PI06 presentation and refresh](docs/development/performance-intelligence.md#dashboard-totals-and-refresh)
preserve measured totals for incomplete captures. Scope and read limits remain
visible. Individual auxiliary counters remain separate.
[PI07 indexed history](docs/development/performance-intelligence.md#indexed-history)
extends bounded local coverage with resumable ingest. Calendar attribution,
per-session coverage and resource consumption have separate evidence scopes.
[PI08–PI11 hybrid integration](docs/development/hybrid-qualification.md)
qualifies the optional native skill, scoped memory tools and cross-runtime
transition locally on macOS arm64. Public installer and platform qualification
remain separate. Model effectiveness remains open.
The [nine-session screen](docs/planning/lite-pre-release-benchmark.md#minimal-screen-for-the-installed-pi01pi05-line)
proposes a matched comparison for the PI01–PI05 line. Execution awaits separate
owner approval. Optional tool visibility, completion and contribution are
tracked as distinct observations.
The Codex-first work proceeds independently of the read-only
[multi-client assessment](docs/architecture/multi-client-readiness.md).
The [pre-release benchmark protocol](docs/planning/lite-pre-release-benchmark.md)
awaits a separately approved run. The [guidance-only Claude MCP pilot](docs/user/claude-mcp-pilot.md)
has bounded local transport evidence. Model-driven use and shared memory are
separate gates and do not precede the Codex-first public package.

## Vision

Build a general-purpose, MIT-licensed framework for reliable AI-assisted work:
organization, automation, security, recovery and evidence-based verification.
The public project remains independent of private projects and infrastructure.

## Authoritative stage sequence

This sequence supersedes the earlier phase numbering. Earlier planned capability
areas remain below as an unimplemented backlog, rather than approved modules.

| Stage | Name | State | Acceptance outcome |
| --- | --- | --- | --- |
| 00 | Project Foundation & Qualification | Accepted / merged PR #2 — broader qualification remains PARTIAL | Audited repository, governance, safe GitHub qualification and independent review |
| 01 | Comprehensive ECC Audit | Accepted / merged PR #3 — qualification remains PARTIAL | Complete pinned feature/license/evidence ledger |
| 02 | Comprehensive Competitive AI Ecosystem Research | Accepted / merged PR #4 — qualification remains PARTIAL | 41 scoped project assessments, source/license evidence and deduplicated capability catalog; runtime and completeness limits retained |
| 03 | Unified Functional Capability Matrix | Accepted / merged PR #5 — qualification remains PARTIAL | Full source accounting; KEEP/IMPROVE/REPLACE/REMOVE/ADD/INTEGRATE/DEFER/RESEARCH decisions, requirements and future benchmark protocol |
| 04 | System Architecture Design | Accepted / merged PR #6 — qualification remains PARTIAL | Nine logical owners, 22 conceptual ports, 18 ADRs and complete accepted requirement allocations; no runtime qualification |
| 05 | Technical Specification | Accepted / merged PR #7 — qualification remains PARTIAL | 24 record contracts, 22 typed ports, nine-table state proposal, eight bounded implementation packages and exact 9 Foundation / 8 MVP criteria |
| 06 | Implementation Foundation | BP01–BP03 published; BP04–BP08 have scoped development evidence | Actual owned wheel install, runtime CLI, security/lifecycle tests and explicit per-platform evidence |

See the [Stage 00 report](docs/reports/stage-00.md),
[checkpoint](docs/reports/stage-00-checkpoint.md) and
[detailed Stages 01–06 plan](docs/planning/stages-01-06.md).
Stage 01 [acceptance closure](docs/reports/stage-01-acceptance.md) preserves the ECC v2.2.3 audit limits. Stage 02 [acceptance closure](docs/reports/stage-02-acceptance.md) preserves its PARTIAL research baseline. Stage 03 [acceptance closure](docs/reports/stage-03-acceptance.md) preserves PARTIAL qualification. Stage 04 [acceptance closure](docs/reports/stage-04-acceptance.md) records unchanged PR #6 merge and passing post-merge CI. Its architecture is accepted as the Stage 05 basis, with PARTIAL qualification retained. Stage 05 [acceptance closure](docs/reports/stage-05-acceptance.md) records unchanged PR #7 merge and post-merge CI. BP01 is authorized and implemented; BP02 is authorized by the BP01 acceptance; its candidate closes no full UCF before integrated qualification.
Core modules require completed audits, approved architecture and specification.

## Stage 00 acceptance checklist

- [x] Inspect initial files, documentation, license and existing automation.
- [x] Inspect authenticated GitHub permissions, rulesets and effective main rules.
- [x] Open a safe control PR without changing main or weakening protections.
- [x] Correct CI job names to match the required ruleset contexts.
- [x] Observe outdated-branch blocking with three successful required checks.
- [x] Record isolated failing-check blocking on a current branch.
- [x] Pass all required CI on the restored foundation proposal and complete independent review (see report and final-head PR checks).
- [x] Owner accepted revision `0dab33c` and authorized merge; [closure evidence](docs/reports/stage-00-acceptance.md) records the merge and post-merge CI.

This checklist is updated from observed evidence; an expected test failure is a
qualification probe, not an accepted final defect. No merge is performed as a test.

## Post-design capability backlog

The following preserves the earlier roadmap's proposed scope. Stages 01–05 decide
what is retained, improved, replaced, removed, added, integrated, deferred or researched. Order and release versions
remain provisional until the architecture and specification gates pass.

| Area | Candidate scope | Future evidence required |
| --- | --- | --- |
| Core and CLI | Initialization, config validation, discovery, logging, diagnostics, versioned interfaces | Clean isolated setup, real CLI behavior, invalid-input tests |
| Skills and agents | Manifests, dependencies, activation, roles, delegation, conflict handling | Valid/invalid loading and reproducible example workflows |
| Hooks and workflows | Events, ordering, prerequisites, timeouts, permissions, cancellation | Positive/negative lifecycle tests and failure propagation |
| Reader and context | Instruction discovery/precedence, pagination, truncation detection, coverage | Oversized fixtures, missing/changed-rule rejection, actual late-rule application |
| Memory and recovery | Provenance, retention, checkpoints, safe resume, stale-state detection, deletion/export | Crash/interruption recovery without duplicated side effects |
| Evidence and verification | Evidence records, independent validation, qualification gates | Reject incomplete, stale and fabricated evidence; preserve partial outcomes |
| Security | Least privilege, trust boundaries, secrets, dependency integrity, isolation | Threat model, permission/path negative tests and independent review |
| AI adapters | Codex first; Claude Code/Gemini CLI later; others researched | Pinned client versions and actual adapter-specific end-to-end behavior |
| Distribution | Install/uninstall, updates, backups, rollback, diagnostics | Clean-machine lifecycle tests on each claimed platform |
| Dashboard | Projects, components, tasks, diagnostics, evidence and controlled configuration | Usability, accessibility, authorization and end-to-end tests; independent CLI |
| Benchmarks | Native tooling, ECC and alternatives under equivalent conditions | Repeated trials, licensed fixtures, raw results, uncertainty and independent review |
| Release | Complete user/developer references, compatibility matrix, migration and notices | All mandatory gates, reproducible artifacts and integrity verification |

macOS is the initial development target; Windows and Linux remain unqualified.
Do not treat a backlog entry, installed host tool or written policy as a working
framework capability. Security and verification apply from the first stage.

## Stage 03 priority proposal

The [priority matrix](docs/research/unified-capabilities/implementation-priorities.md) proposes 9 Foundation contracts and 8 MVP behaviors, followed by 32 Alpha, 24 Beta, 2 Release Candidate, 1 Stable-localization and 12 Future entries (including the excluded branding behavior). These are requirement cohorts, not modules or release commitments. Stable 1.0 also requires all cumulative qualification gates. No delivery dates are assigned.

## Stage 04 design proposal

The [architecture](docs/architecture/system-design/README.md) assigns all 87 candidate behaviors and the branding exclusion, 28 innovation views, 21 package families and 334 prerequisites. It proposes a local modular monolith with Python/SQLite/JSON/TOML, independently qualified adapters and unchanged security/instruction gates across efficiency profiles. The initial 9 Foundation / 8 MVP contracts remain an offline vertical slice; beginner bundles, arbitrary execution and native support need later admission/tests. Owner architecture approval is recorded; technology/artifact qualification remains open.

## Release planning

No software version is assigned by Stage 00. Candidate pre-release milestones may
cover core/CLI, skills/workflows, context/recovery, evidence/verification and initial
adapter/distribution slices after design approval. Publish a stable `1.0.0` only
when documented compatibility, installation, recovery, security and regression
gates pass. Use SemVer as defined in [CHANGELOG.md](CHANGELOG.md).

## Maintenance

Every stage requires technical and user documentation, relevant tests, evidence,
known limitations, changelog/roadmap updates, a PR, CI and independent review.
Record source/license decisions before reuse and sanitize every public push.
Track accepted work in GitHub; proposals do not constitute release commitments.

## Stage 05 implementation readiness proposal

The [specification](docs/specification/stage-05/README.md) retains C01–C09 and all prior allocations. BP01 first delivers a trusted installable CLI with runtime-only diagnostics; BP02–BP04 Foundation, BP05–BP07 MVP and BP08 integrated release qualification follow. No third-party Python runtime dependency is selected. Exact runtime/build/backend/platform intake gates apply before execution/release; future native integration gates do not block independently authored source. This specification is the historical implementation baseline. The [public verification record](docs/reports/public-status.md) tracks later package and benchmark evidence.

## BP01 actual foundation

Implemented version 0.1.0a1: C01 output construction, C08 runtime CLI and C09 trusted
startup/owned pure-wheel lifecycle. [Report](docs/reports/bp01.md),
[installation](docs/user-guide/installation.md) and [usage](docs/user-guide/usage.md)
record actual tests, artifacts and limits. BP01 alone closes no full UCF; all 9
Foundation/8 MVP original criteria still require their assigned later packages and
BP08 integrated qualification. BP01 was accepted: [closure](docs/reports/bp01-acceptance.md). Its qualification remains PARTIAL.


## BP02 foundation

Version 0.1.0a2 adds C01 strict format/domain validation, C02 exact process-local
capabilities and C03 metadata-only same-handle/loose-Git source identity. No C06 state,
BP03 discovery or new runtime dependency. [Report](docs/reports/bp02.md),
[API scope](docs/development/bp02.md), [persistent limits](docs/reports/foundation-limitations.json)
and [durable pre-release procedure](docs/development/release-artifacts.md).
UCF-006/019/053 remain candidates requiring original criteria and BP08; Windows
source backend and inherited BP01 limits prevent overall PASS. The recorded result applies to BP02.


## Lite and local qualification

Native PKG payload privacy and merge-identity review have dedicated checks.
Clean-system installation remains a separate release criterion. Native Windows project preparation and
interactive physical qualification are tracked separately.

The first Lite release requires one installer or settings opt-in for
automatic integration and a clean-system acceptance run for every
advertised platform. Ordinary Codex remains the primary entry point.
[Onboarding and platform gates](docs/planning/lite-public-delivery.md#first-release-onboarding-contract)

The POSIX installer adapter adds an opt-in shell entry for ordinary local
launches. Native SessionStart discovery remains advisory. An identity-bound
Windows enrollment route and clean installer journeys remain release gates.
The held NTFS project scope has dedicated native tests. Windows opt-in still
requires a native launcher and safe registry and project configuration publication.
The clean journey includes unmarked empty-folder startup and native trust followed
by automatic enrollment. Check the terminal status before a model turn.
Installer artifact metadata and outgoing Git identities are checked before
candidate publication. The readiness record tracks the native empty-folder
and shared App Server evidence separately from clean-system acceptance.

Native project discovery preview uses the existing registry and optional
project memory. Qualify per-operation scope, move/rebind and rollback against
the interactive client before migrating existing profiles. Track host runtime
checks independently of installer and public distribution qualification.
The [native CLI guide](docs/user/codex-project.md#native-project-discovery-preview)
records the operator-observed suggestion, exact-folder trust for standalone
projects, and the isolated check of the same-session command emitted by the
hook. The preview uses explicit user input and native Codex review. Directory
status and identity-bound move suggestions are separate from rebind
authorization. The [Lite user guide](docs/user-guide/lite-start-here.md) links
the current installer, recovery and qualification instructions.

The accepted Lite direction keeps Codex native and makes context, memory, review,
and telemetry support bounded or optional. Current priorities are the remaining
SM01_CORE criteria, verified continuity and privacy, and separately qualified
public macOS distribution. Linux and Windows retain their own qualification
tracks. The [guided archive](docs/user-guide/macos-lite-delivery.md) adds an
macOS arm64 ZIP and Terminal routes with direct vendor runtime acquisition.
A separate native PKG wrapper stages the same commands for graphical trials.
Its inert lab mode gives operator-led tests their own path and receipt. The
macOS arm64 guided install keeps a dedicated per-user uninstaller. Native
receipt cleanup and the remaining OS adapters have their own acceptance tests.
The installer candidates now include Intel PKG and ZIP, Linux x64 and arm64 ZIP,
and Windows x64 ZIP and graphical EXE. The Windows candidate uses a native
NTFS selector for lifecycle transitions. Interactive Windows Settings and
clean-system qualification remain open. Linux DEB and RPM are evaluated in the
[portable installer guide](docs/user-guide/portable-lite-delivery.md). Clean macOS arm64
qualification is NOT_RUN and does not gate cross-assembly of those candidates.
The [release-readiness record](docs/reports/lite-release-readiness.md) tracks
current installer evidence, dashboard behavior and remaining promotion gates.
The [benchmark protocol](docs/planning/lite-pre-release-benchmark.md) freezes
seven scenarios for offline preparation and requires separate approval before
model execution. The [completed pilot](docs/reports/lite-three-arm-pilot.md)
records the three outcomes, including the later interactive run with successful
Lite MCP delivery. The [scoped candidate screen](docs/planning/lite-pre-release-benchmark.md#scoped-candidate-screen)
covered nine sessions. The three Lite sessions used native work without MCP.
One separately approved [controlled proof of cited memory](docs/reports/lite-three-arm-pilot.md#controlled-cited-memory-proof)
passed. Natural adoption and comparative efficiency remain open.
[Project enrollment and discovery](docs/user/codex-project.md#enroll-a-new-or-imported-project)
add optional session support around one admitted installation. The passive
Dashboard distinguishes last confirmed MCP use from integration availability.

Publisher authentication and clean-system
qualification remain release gates. [Architecture and evidence](docs/reports/public-status.md#lite-execution)
The [SM-01 report](docs/reports/sm01-local-qualification.md) tracks the remaining
criteria, the [capability register](docs/reports/capability-progress.md) covers
all 87 planned capabilities, and the [comparison](docs/reports/functional-comparison.md)
covers the separate 104-area assessment. The
[isolated owner-attested trial](docs/reports/sm01-local-qualification.md#isolated-owner-attested-task-trial)
adds local UCF-043 and UCF-060 evidence. Interactive client and distribution
qualification remain separate. The
[pre-integration roadmap](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/ROADMAP.md)
preserves the historical package checkpoints and gate decisions.

## BP03 and Stable gates

[BP03](docs/reports/bp03.md): actual declared hierarchy/source accounting, inert
bundle metadata/dependency/resource-owner pins and stdin skills/agents list/show.
No native delivery, installation/activation or database. [BP02 closure](docs/reports/bp02-acceptance.md)
retains all limits. [Persistent release gates](docs/reports/foundation-limitations.json)
identify package, platform and security limits for this baseline.

Before Stable1.0, every valuable ECC behavior requires actual equivalent, verified
integration, justified tested replacement or explicit accepted exclusion. Preserve
all1644 source mappings; they are not1644 unique product features.
[Gate and structural validation](docs/development/ecc-parity-gate.md) cannot infer
parity from documentation or package associations. Final three-arm Codex alone/ECC/
AreXoN benchmark must pass preregistered quality/completeness/security and telemetry
admission with full overhead and uncertainty. [Protocol002 and public fixtures](docs/research/unified-capabilities/benchmark-protocol.json)
define the earlier protocol. See the [actual historical observations](docs/reports/public-status.md#tests-and-performance) and their remaining limits. Full Stable parity qualification remains open.
