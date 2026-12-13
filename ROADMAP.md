# AreXoN AI Framework — Development Roadmap

Status: BP01 accepted; BP02 accepted; BP03 accepted; BP04 state/journal candidate; overall PARTIAL. No stable framework release,
qualified AI-client integration or benchmark superiority is claimed.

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
| 06 | Implementation Foundation | BP01–BP03 accepted / merged PR #8/#9/#10; BP04 candidate; BP05–BP08 NOT_RUN | Actual owned wheel install, runtime CLI, security/lifecycle tests and explicit per-platform evidence |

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

The [specification](docs/specification/stage-05/README.md) retains C01–C09 and all prior allocations. BP01 first delivers a trusted installable CLI with runtime-only diagnostics; BP02–BP04 Foundation, BP05–BP07 MVP and BP08 integrated release qualification follow. No third-party Python runtime dependency is selected. Exact runtime/build/backend/platform intake gates apply before execution/release; future native integration gates do not block independently authored source. This historical specification is now accepted for implementation. BP01 product tests exist; benchmarks and later-package behavior remain NOT_RUN. BP01 owner acceptance authorizes BP02; BP03 is owner-authorized; STOP before BP05 owner acceptance.

## BP01 actual foundation

Implemented version 0.1.0a1: C01 output construction, C08 runtime CLI and C09 trusted
startup/owned pure-wheel lifecycle. [Report](docs/reports/bp01.md),
[installation](docs/user-guide/installation.md) and [usage](docs/user-guide/usage.md)
record actual tests, artifacts and limits. BP01 alone closes no full UCF; all 9
Foundation/8 MVP original criteria still require their assigned later packages and
BP08 integrated qualification. BP01 was accepted: [closure](docs/reports/bp01-acceptance.md). Its qualification remains PARTIAL.


## BP02 actual foundation candidate

Version 0.1.0a2 adds C01 strict format/domain validation, C02 exact process-local
capabilities and C03 metadata-only same-handle/loose-Git source identity. No C06 state,
BP03 discovery or new runtime dependency. [Report](docs/reports/bp02.md),
[API scope](docs/development/bp02.md), [persistent limits](docs/reports/foundation-limitations.json)
and [durable pre-release procedure](docs/development/release-artifacts.md).
UCF-006/019/053 remain candidates requiring original criteria and BP08; Windows
source backend and inherited BP01 limits prevent overall PASS. BP03 is owner-authorized; BP04 is owner-authorized and remains a separate acceptance gate.


## BP03 and Stable gates

[BP03](docs/reports/bp03.md): actual declared hierarchy/source accounting, inert
bundle metadata/dependency/resource-owner pins and stdin skills/agents list/show.
No native delivery, installation/activation or database. [BP02 closure](docs/reports/bp02-acceptance.md)
retains all limits. [Persistent release gates](docs/reports/foundation-limitations.json)
identify package/platform/security impact and removal tests. BP04 is implemented within its bounded candidate scope; BP05 remains NOT_RUN.

Before Stable1.0, every valuable ECC behavior requires actual equivalent, verified
integration, justified tested replacement or explicit accepted exclusion. Preserve
all1644 source mappings; they are not1644 unique product features.
[Gate and structural validation](docs/development/ecc-parity-gate.md) cannot infer
parity from documentation or package associations. Final three-arm Codex alone/ECC/
AreXoN benchmark must pass preregistered quality/completeness/security and telemetry
admission with full overhead and uncertainty. [Protocol002 and public fixtures](docs/research/unified-capabilities/benchmark-protocol.json)
are prepared; all actual benchmark runs remain NOT_RUN. No implementation delay or
new general research phase is introduced by this future acceptance requirement.

## BP04 acceptance gate

[BP04](docs/reports/bp04.md) delivers private project metadata state, immutable
CAS/edges, scoped operation/audit journals, unverified rights intake and bounded
metadata-only backup/isolated restore. [Exact acceptance](docs/reports/bp04-acceptance-matrix.csv)
tracks UCF-059/067/069 and T06-INTEGRATION-01/T06-RECOVERY-01 without closing full
native/BP08 capabilities. Project CLI uses an explicit reviewed operator boundary.
All prior limitations remain; retained objects/hot-journal repair are blocked,
not omitted. [BP03 closure](docs/reports/bp03-acceptance.md) records normal merge,
postmerge CI and16verified permanent Pre-release assets.

The1644-row ECC progress ledger distinguishes planned scope, partial implementation,
package-test evidence, unqualified parity and unaccepted exclusions. Zero runtime
parity is qualified. Stable1.0 remains blocked by actual equivalents/integrations/
replacements or owner-accepted exclusions plus the preregistered three-arm benchmark.
The12public scenarios/protocol are preserved; the full benchmark is NOT_RUN.
No BP05 implementation before owner acceptance of BP04.

Hosted BP04 state qualification is BLOCKED by FND-L10: stock Linux SQLite3.46.1
and macOS/Windows3.50.4 are below the accepted3.51.3 floor. Initially41required BP04 tests
per cell are skipped, never passed. Local admitted macOS3.54.0 is a separate
positive fixture; see [platform evidence](docs/reports/bp04-platforms.json).
Do not delay independent local-core work or weaken native release admission.

Product progress: [87-capability register](docs/reports/capability-progress.md), with separate implementation and functional qualification status. BP04 SQLite compatibility and integrity review remain open; no qualification promotion.

The descriptor-lifetime correction now has46applicable local BP04 regression cases; hosted positive product qualification remains BLOCKED. [SQ-COMPAT-01](docs/development/sqlite-compatibility.md) proposes exact-build compatibility qualification, subject to owner approval; the production floor is unchanged.

SQ-COMPAT-01 research/mechanisms/tests are owner-authorized. [Exact-build research](docs/research/sqlite-qualification/README.md) remains NOT_ADMITTED and production minimum3.51.3 is unchanged. BP05 and merge remain stopped; native SQLite and safe Windows filesystem qualification are separate gates. The87-ID register now carries implementation, functional, platform and ECC axes.
