# AreXoN AI Framework — Development Roadmap

Status: research and foundation qualification. No installable framework release,
qualified runtime integration or benchmark superiority is claimed.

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
| 04 | System Architecture Design | PARTIAL / PROPOSED — owner acceptance pending | Nine logical owners, 22 conceptual ports, 18 ADRs and complete accepted requirement allocations; no runtime qualification |
| 05 | Technical Specification | NOT_RUN | Testable interfaces and implementation scope accepted |
| 06 | Implementation Foundation | NOT_RUN | Minimal approved executable foundation with qualification evidence |

See the [Stage 00 report](docs/reports/stage-00.md),
[checkpoint](docs/reports/stage-00-checkpoint.md) and
[detailed Stages 01–06 plan](docs/planning/stages-01-06.md).
Stage 01 [acceptance closure](docs/reports/stage-01-acceptance.md) preserves the ECC v2.2.3 audit limits. Stage 02 [acceptance closure](docs/reports/stage-02-acceptance.md) preserves its PARTIAL research baseline. Stage 03 [acceptance closure](docs/reports/stage-03-acceptance.md) preserves PARTIAL qualification. Stage 04 was explicitly authorized; its [architecture proposal](docs/architecture/system-design/README.md) remains PARTIAL and awaits owner acceptance. Stage 05 remains NOT_RUN and requires a subsequent owner instruction.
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

The [architecture](docs/architecture/system-design/README.md) assigns all 87 candidate behaviors and the branding exclusion, 28 innovation views, 21 package families and 334 prerequisites. It proposes a local modular monolith with Python/SQLite/JSON/TOML, independently qualified adapters and unchanged security/instruction gates across efficiency profiles. The initial 9 Foundation / 8 MVP contracts remain an offline vertical slice; beginner bundles, arbitrary execution and native support need later admission/tests. Technology/artifact qualification and owner architecture approval remain open.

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
