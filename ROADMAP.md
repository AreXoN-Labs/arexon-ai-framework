# AreXoN AI Framework — Development Roadmap

Status: Research and planning. All milestones below are proposed unless explicitly marked as completed. No release dates or compatibility guarantees are implied.

## Vision

Build a general-purpose, open-source framework for reliable AI-assisted work, with modular skills, agents, automation, context management, and evidence-based verification. Trading-specific algorithms and private project data are outside the public framework scope.

## Milestones

| Phase | Scope | Target outcome |
|---|---|---|
| 00 | Repository foundation | Governance and documentation |
| 01 | Ecosystem research | Verified feature and license inventory |
| 02 | Architecture | Reviewed technical specification |
| 03 | Core and CLI | Minimal runnable framework |
| 04 | Skills and agents | Extensible component registry |
| 05 | Hooks and workflows | Controlled automation |
| 06 | Reader and context | Verifiable instruction delivery |
| 07 | Memory and recovery | Persistent, recoverable project state |
| 08 | Evidence and verification | Reproducible task qualification |
| 09 | Security | Enforced permission boundaries |
| 10 | Integrations | Qualified Codex adapter |
| 11 | Distribution | Installation, updates and rollback |
| 12 | Dashboard | Management interface |
| 13 | Evaluation | Reproducible comparative benchmarks |
| 14 | Stable release | Qualified 1.0.0 distribution |

## Phase 00 — Repository foundation

- [ ] Establish public repository, MIT license and third-party attribution policy.
- [ ] Publish README, security policy, contribution guide, code of conduct, roadmap and changelog.
- [ ] Configure issue templates, pull request templates and branch protection.
- [ ] Establish CI, secret scanning and dependency review.

Exit criteria: repository settings verified, documentation links checked, and no private data in tracked files or history.

## Phase 01 — Ecosystem research

- [ ] Inventory ECC and other relevant frameworks at pinned revisions.
- [ ] Compare skills, agents, hooks, memory, context, integrations and verification.
- [ ] Record licenses, provenance, dependencies and platform constraints.
- [ ] Classify features as adopt, integrate, independently implement, defer or reject.
- [ ] Define baseline tasks and comparison methodology.

Exit criteria: reviewed feature matrix with source references, license decisions and explicit gaps. No superiority claims without evidence.

## Phase 02 — Architecture

- [ ] Define module boundaries, public interfaces and configuration schemas.
- [ ] Specify adapter capability negotiation and version compatibility.
- [ ] Define task lifecycle, state transitions and error taxonomy.
- [ ] Establish threat model, trust boundaries and data retention rules.
- [ ] Record architecture decisions and migration strategy.

Exit criteria: approved specifications and testable acceptance criteria before implementation.

## Phase 03 — Core and CLI

- [ ] Implement project initialization, configuration validation and component discovery.
- [ ] Implement structured logging, diagnostics and deterministic error handling.
- [ ] Define versioned plugin contracts and dependency resolution.
- [ ] Provide initial CLI commands for status, initialization and diagnostics.

Exit criteria: clean installation in an isolated environment, documented CLI behavior and passing unit and integration tests.

## Phase 04 — Skills and agents

- [ ] Define skill manifests, discovery, dependencies and activation rules.
- [ ] Implement agent profiles, role boundaries and task delegation.
- [ ] Add reusable engineering, documentation, testing and review skills.
- [ ] Implement conflict detection and explicit project-level overrides.
- [ ] Document authoring, validation and extension examples.

Exit criteria: reproducible component loading, invalid manifest rejection and tested example workflows.

## Phase 05 — Hooks and workflows

- [ ] Define lifecycle events and hook execution contracts.
- [ ] Implement timeouts, failure policies, execution logs and cancellation.
- [ ] Support ordered workflows with explicit prerequisites and approval gates.
- [ ] Prevent untrusted hooks from silently executing privileged actions.

Exit criteria: positive and negative lifecycle tests, bounded execution and verified failure propagation.

## Phase 06 — Smart Reader and Context Engine

- [ ] Discover applicable instruction files and preserve precedence.
- [ ] Support paginated delivery of large instructions with stable locators.
- [ ] Detect truncation, missing sections and changed source content.
- [ ] Record content coverage separately from demonstrated rule application.
- [ ] Measure context size and select relevant material without silently discarding mandatory rules.

Exit criteria: fixtures exceeding native context-loading limits, verified late-rule application tests and explicit partial states. Complete delivery does not prove semantic understanding.

## Phase 07 — Memory and Recovery

- [ ] Implement versioned project knowledge with provenance and retention controls.
- [ ] Record task checkpoints, completed steps and unresolved dependencies.
- [ ] Support interruption recovery and safe continuation.
- [ ] Detect stale checkpoints and changed project state.
- [ ] Provide deletion and export controls for stored project knowledge.

Exit criteria: interruption and crash-recovery tests, no duplicate side effects on resume, and documented recovery limits.

## Phase 08 — Evidence Engine and Quality Gates

- [ ] Define evidence records with source, timestamp, locator and result.
- [ ] Distinguish observed execution, inferred conclusions and unverified claims.
- [ ] Implement independent verification of required artifacts and test results.
- [ ] Enforce explicit PASS, PARTIAL, FAIL, BLOCKED and NOT_RUN states.
- [ ] Require release gates to reject missing mandatory evidence.

Exit criteria: negative tests demonstrate rejection of incomplete, stale or fabricated evidence; scoped success cannot become global PASS.

## Phase 09 — Security Engine

- [ ] Enforce least privilege and explicit authorization for sensitive operations.
- [ ] Protect secrets in logs, configuration and generated artifacts.
- [ ] Treat external instructions and plugin content as untrusted input.
- [ ] Validate dependency integrity and update provenance.
- [ ] Test permission denial, unsafe path handling and isolation boundaries.

Exit criteria: threat-model review, independent security assessment and resolution of release-blocking findings. Security controls must begin in earlier phases, not wait for this milestone.

## Phase 10 — AI environment integrations

| Environment | Priority | Status |
|---|---|---|
| OpenAI Codex | First | Planned |
| Claude Code | Subsequent | Planned |
| Gemini CLI | Subsequent | Planned |
| Cursor, GitHub Copilot, OpenCode | Research | Unqualified |
| Local models | Research | Unqualified |

- [ ] Pin and document tested client versions.
- [ ] Validate supported lifecycle events and instruction delivery.
- [ ] Test authentication isolation without exposing credentials.
- [ ] Report unsupported capabilities rather than simulating them.

Exit criteria: adapter-specific compatibility matrix and real end-to-end tests. ECC compatibility is a research target, not a current guarantee.

## Phase 11 — Distribution and diagnostics

- [ ] Provide reproducible installation and uninstall procedures.
- [ ] Implement system diagnostics and versioned updates.
- [ ] Support configuration backups and rollback.
- [ ] Qualify macOS first, then Windows and Linux separately.
- [ ] Evaluate package distribution channels after packaging requirements are known.

Exit criteria: clean-machine installation, upgrade, rollback and uninstall tests on each claimed platform.

## Phase 12 — Dashboard

- [ ] Display projects, components, tasks, checkpoints and evidence.
- [ ] Expose diagnostics, test results and supported usage metrics.
- [ ] Provide controlled configuration and component management.
- [ ] Protect local access and sensitive information.

Exit criteria: usability, accessibility, authorization and end-to-end tests. CLI functionality must remain available independently.

## Phase 13 — Testing and benchmarks

- [ ] Compare native AI tooling, ECC and AreXoN under equivalent conditions.
- [ ] Pin models, client versions, tasks, inputs and evaluation criteria.
- [ ] Measure correctness, instruction compliance, token usage, runtime, recovery and regressions.
- [ ] Repeat trials and report failures, variability and limitations.
- [ ] Publish reproducible fixtures and sanitized results.

Exit criteria: independently reviewed methodology and results. Report trade-offs, not just favorable outcomes.

## Phase 14 — Stable release

- [ ] Complete installation, quickstart, user, developer and API documentation.
- [ ] Publish supported platform and integration matrices.
- [ ] Complete regression, security and recovery qualification.
- [ ] Publish changelog, migration instructions and third-party notices.
- [ ] Produce versioned release artifacts with integrity checks.

Exit criteria: all mandatory release gates pass, remaining limitations are documented, and installation is reproducible.

## Release strategy

| Release | Intended scope |
|---|---|
| 0.1.0-alpha | Minimal core and CLI |
| 0.2.0-alpha | Skills, agents and controlled workflows |
| 0.3.0-alpha | Reader, context and recovery |
| 0.4.0-alpha | Evidence and verification |
| 0.5.0-beta | Qualified initial integration and distribution |
| 1.0.0-rc | Release candidate after qualification |
| 1.0.0 | Stable release after mandatory gates pass |

Version assignments are provisional and may change with architecture and testing results. No calendar commitments are made.

## Continuous engineering requirements

Every phase must include documentation, automated tests where applicable, security review, provenance and license checks, and explicit acceptance evidence. Public commits must exclude credentials, private datasets, proprietary trading logic and machine-specific production configuration. Use small reviewed changes and maintain a changelog. Publish verified progress incrementally rather than waiting for the final release.

## Roadmap maintenance

Track work through GitHub Issues and milestones. Update this document when scope or acceptance criteria change. Mark items complete only after evidence is recorded. Link completed milestones to relevant pull requests, tests and release notes. Community proposals are welcome, but do not constitute release commitments.
